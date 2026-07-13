"""EzLang 命令行工具入口"""

from __future__ import annotations

import argparse
import glob
import hashlib
import importlib
import importlib.util
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile
from dataclasses import dataclass, field
from io import BytesIO
from pathlib import Path, PurePosixPath
from types import ModuleType
from typing import Any

ROOT = Path(__file__).resolve().parents[1]

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    tomllib = None

llvm = None
_llvm_import_error: ModuleNotFoundError | ImportError | None = None
_analyze = None
_compile_source = None
_compiler_import_error: ModuleNotFoundError | ImportError | None = None
_parser_modules = None

VERSION = "0.1.0"
NATIVE_UNSUPPORTED = {"android", "ios", "emcc", "freestanding"}
VALID_ARCHES = {"x86_64", "aarch64", "arm", "wasm32", "riscv64"}
VALID_OSES = {"linux", "macos", "windows", "android", "ios", "emcc", "freestanding"}
TARGET_TRIPLES = {
    ("x86_64", "linux"): "x86_64-unknown-linux-gnu",
    ("aarch64", "linux"): "aarch64-unknown-linux-gnu",
    ("arm", "linux"): "armv7-unknown-linux-gnueabihf",
    ("riscv64", "linux"): "riscv64-unknown-linux-gnu",
    ("x86_64", "windows"): "x86_64-pc-windows-msvc",
    ("x86_64", "macos"): "x86_64-apple-darwin",
    ("aarch64", "macos"): "aarch64-apple-darwin",
    ("aarch64", "android"): "aarch64-linux-android",
    ("arm", "android"): "armv7-linux-androideabi",
    ("aarch64", "ios"): "arm64-apple-ios",
    ("wasm32", "emcc"): "wasm32-unknown-emscripten",
    ("x86_64", "freestanding"): "x86_64-unknown-none",
    ("aarch64", "freestanding"): "aarch64-unknown-none",
    ("riscv64", "freestanding"): "riscv64-unknown-none-elf",
}
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")
IMPORT_RE = re.compile(r'\bfrom\s+"([^"]+)"\s+import\s*\{')
IMPORT_DECL_RE = re.compile(r'\bfrom\s+"([^"]+)"\s+import\s*\{([^}]*)\}\s*;?')
DEFAULT_ENTRY_CANDIDATES = (
    "src/main.ez",
    "src/index.ez",
    "main.ez",
    "index.ez",
)


@dataclass
class OutputConfig:
    arch: str
    os: str
    dir: Path
    triple: str
    sdk: Path | None = None


@dataclass
class PluginConfig:
    name: str
    args: list[str] = field(default_factory=list)


@dataclass
class LoadedPlugin:
    config: PluginConfig
    module: ModuleType


@dataclass
class ProjectConfig:
    path: Path
    root: Path
    name: str
    version: str
    description: str = ""
    main: Path | None = None
    optimize: int = 0
    public: bool = True
    registry: str | None = None
    outputs: list[OutputConfig] = field(default_factory=list)
    deps: dict[str, str] = field(default_factory=dict)
    extern_search_paths: dict[str, list[Path]] = field(default_factory=dict)
    workspace_members: list[str] = field(default_factory=list)
    plugins: list[PluginConfig] = field(default_factory=list)
    log_compile_min_level: int | None = None
    warnings: list[str] = field(default_factory=list)


class CliError(Exception):
    pass


class EzArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        print(f"{self.prog}: error: {message}", file=sys.stderr)
        raise SystemExit(2)


def build_parser() -> argparse.ArgumentParser:
    parser = EzArgumentParser(prog="ez", description="EzLang 工具链")
    parser.add_argument("--version", action="store_true", help="显示版本号")
    parser.add_argument("-v", "--verbose", action="count", default=0, help="输出更多诊断")
    subparsers = parser.add_subparsers(dest="command")

    init = subparsers.add_parser("init", help="初始化 EzLang 项目")
    init.add_argument("path", nargs="?", default=".", help="项目目录，默认当前目录")
    init.add_argument("--name", help="项目名称，默认使用目录名")
    init.add_argument("--template", help="从远程 git 仓库拉取模板初始化")
    init.set_defaults(func=cmd_init)

    build = subparsers.add_parser("build", help="编译项目并生成目标产物")
    _add_project_arg(build)
    build.set_defaults(func=cmd_build)

    run = subparsers.add_parser("run", help="编译并运行本地目标")
    _add_project_arg(run)
    run.add_argument("path", nargs="?", help="要运行的 .ez 文件；省略时运行 project.toml 的入口")
    run.set_defaults(func=cmd_run)

    test = subparsers.add_parser("test", help="编译并执行 EzLang 测试")
    _add_project_arg(test)
    test.add_argument("paths", nargs="*", help="测试文件或目录，默认查找 tests/ 下的 .ez 文件")
    test.set_defaults(func=cmd_test)

    install = subparsers.add_parser("install", help="安装 project.toml 声明的依赖")
    _add_project_arg(install)
    install.add_argument("-g", "--global", action="store_true", dest="global_install", help="把版本依赖安装到全局缓存")
    install.set_defaults(func=cmd_install)

    fmt = subparsers.add_parser("fmt", help="格式化 EzLang 源文件")
    _add_project_arg(fmt)
    fmt.add_argument("paths", nargs="*", help="要检查的文件或目录")
    fmt.add_argument("--dry-run", "--check", action="store_true", dest="check", help="只检查不修改")
    fmt.set_defaults(func=cmd_fmt)

    bootstrap_status = subparsers.add_parser("bootstrap-status", help="检查 EzLang 自举路线状态")
    _add_project_arg(bootstrap_status)
    bootstrap_status.set_defaults(func=cmd_bootstrap_status)

    bootstrap_check = subparsers.add_parser("bootstrap-check", help="构建并运行 EzLang 自举编译器 smoke")
    _add_project_arg(bootstrap_check)
    bootstrap_check.add_argument("--work-dir", help="自举检查临时输出目录；默认使用系统临时目录")
    bootstrap_check.add_argument("--quick", action="store_true", help="只运行 stage1 快速自举门禁")
    bootstrap_check.set_defaults(func=cmd_bootstrap_check)

    release = subparsers.add_parser("release", help="打包并发布当前项目")
    _add_project_arg(release)
    release.add_argument("--dry-run", action="store_true", help="只校验不发布")
    release.set_defaults(func=cmd_release)
    return parser


def _add_project_arg(parser: argparse.ArgumentParser):
    parser.add_argument("--project", help="project.toml 路径；默认从当前目录向上查找")


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
        if args.version:
            print(f"ezlang {VERSION}")
            return 0
        if not hasattr(args, "func"):
            parser.print_help()
            return 0
        return args.func(args)
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 1
    except CliError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


def _load_compiler_modules():
    global _analyze, _compile_source, _compiler_import_error
    if _analyze is not None and _compile_source is not None:
        return _analyze, _compile_source
    _prefer_compiler_venv_site_packages()
    try:
        from semantic.analyzer import analyze as loaded_analyze
        from codegen.llvm_codegen import compile_source as loaded_compile_source
    except (ModuleNotFoundError, ImportError) as first_exc:
        compiler_src = ROOT / "compiler" / "src"
        if str(compiler_src) not in sys.path:
            sys.path.insert(0, str(compiler_src))
        try:
            from semantic.analyzer import analyze as loaded_analyze
            from codegen.llvm_codegen import compile_source as loaded_compile_source
        except (ModuleNotFoundError, ImportError) as exc:
            _compiler_import_error = exc
            missing = getattr(exc, "name", None) or str(exc)
            raise CliError(f"编译器依赖不可用: {missing}。请先在仓库根目录执行 `pip install -e .`") from first_exc
    _analyze = loaded_analyze
    _compile_source = loaded_compile_source
    _compiler_import_error = None
    return _analyze, _compile_source


class _SyntaxErrorCollector:
    """收集 ANTLR 语法错误，避免 fmt 输出原始 traceback。"""

    def __init__(self):
        from antlr4.error.ErrorListener import ErrorListener

        class Collector(ErrorListener):
            def __init__(self):
                self.errors: list[str] = []

            def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
                self.errors.append(f"行 {line}:{column} - {msg}")

            def reportAmbiguity(self, recognizer, dfa, startIndex, stopIndex, exact, ambigAlts, configs):
                pass

            def reportAttemptingFullContext(self, recognizer, dfa, startIndex, stopIndex, conflictingAlts, configs):
                pass

            def reportContextSensitivity(self, recognizer, dfa, startIndex, stopIndex, prediction, configs):
                pass

        self.listener = Collector()

    @property
    def errors(self) -> list[str]:
        return self.listener.errors


def _load_parser_modules():
    global _parser_modules
    if _parser_modules is not None:
        return _parser_modules
    _prefer_compiler_venv_site_packages()
    try:
        from antlr4 import CommonTokenStream, InputStream
        from parser.EzLangLexer import EzLangLexer
        from parser.EzLangParser import EzLangParser
    except (ModuleNotFoundError, ImportError) as first_exc:
        compiler_src = ROOT / "compiler" / "src"
        if str(compiler_src) not in sys.path:
            sys.path.insert(0, str(compiler_src))
        try:
            from antlr4 import CommonTokenStream, InputStream
            from parser.EzLangLexer import EzLangLexer
            from parser.EzLangParser import EzLangParser
        except (ModuleNotFoundError, ImportError) as exc:
            missing = getattr(exc, "name", None) or str(exc)
            raise CliError(f"解析器依赖不可用: {missing}。请先在仓库根目录执行 `pip install -e .`") from first_exc
    _parser_modules = (CommonTokenStream, InputStream, EzLangLexer, EzLangParser)
    return _parser_modules


def _prefer_compiler_venv_site_packages() -> None:
    site_root = ROOT / "compiler" / "venv" / "lib"
    if not site_root.exists():
        return
    for site_packages in sorted(site_root.glob("python*/site-packages"), reverse=True):
        site_text = str(site_packages)
        if site_text not in sys.path:
            sys.path.insert(0, site_text)


def _parse_ez_source_errors(source: str) -> list[str]:
    CommonTokenStream, InputStream, EzLangLexer, EzLangParser = _load_parser_modules()
    errors = _SyntaxErrorCollector()
    if sys.getrecursionlimit() < 20000:
        sys.setrecursionlimit(20000)
    lexer = EzLangLexer(InputStream(source))
    lexer.removeErrorListeners()
    lexer.addErrorListener(errors.listener)
    parser = EzLangParser(CommonTokenStream(lexer))
    parser.removeErrorListeners()
    parser.addErrorListener(errors.listener)
    parser.compilationUnit()
    return errors.errors


def _load_llvm_binding():
    global llvm, _llvm_import_error
    if llvm is not None:
        return llvm
    try:
        from llvmlite import binding as loaded_llvm
    except (ModuleNotFoundError, ImportError) as exc:
        _llvm_import_error = exc
        return None
    llvm = loaded_llvm
    _llvm_import_error = None
    return llvm


def cmd_init(args) -> int:
    target = _resolve_path(Path.cwd(), args.path)
    if args.template:
        _init_from_git_template(target, args.template)
    else:
        _init_default_project(target, args.name)
    print(f"initialized {target}")
    return 0


def _init_default_project(target: Path, name: str | None):
    if target.exists() and not target.is_dir():
        raise CliError(f"项目路径不是目录: {target}")
    target.mkdir(parents=True, exist_ok=True)
    project_file = target / "project.toml"
    main_file = target / "src" / "main.ez"
    if project_file.exists():
        raise CliError(f"project.toml 已存在: {project_file}")
    if main_file.exists():
        raise CliError(f"入口文件已存在: {main_file}")
    project_name = (name or target.name or "ez_project").strip()
    if not project_name:
        raise CliError("项目名称不能为空")
    main_file.parent.mkdir(parents=True, exist_ok=True)
    project_file.write_text(
        f"""
[project]
name = "{project_name}"
version = "0.1.0"
main = "src/main.ez"
public = false
optimize = 2

[[output]]
arch = "{_native_arch()}"
os = "{_native_os()}"
dir = "dist/{_native_os()}-{_native_arch()}"
""".strip()
        + "\n",
        encoding="utf-8",
    )
    main_file.write_text(
        'from "std/io" import { println };\n\n'
        f'println(msg = "Hello from {project_name}");\n',
        encoding="utf-8",
    )


def _init_from_git_template(target: Path, template: str):
    if target.exists() and not target.is_dir():
        raise CliError(f"项目路径不是目录: {target}")
    target.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ez-init-") as temp_dir:
        clone_dir = Path(temp_dir) / "template"
        completed = subprocess.run(
            ["git", "clone", "--depth", "1", template, str(clone_dir)],
            text=True,
            capture_output=True,
        )
        if completed.returncode != 0:
            detail = completed.stderr.strip() or completed.stdout.strip()
            raise CliError(f"模板拉取失败: {detail}")
        _copy_template_contents(clone_dir, target)


def _copy_template_contents(source: Path, target: Path):
    for child in source.iterdir():
        if child.name == ".git":
            continue
        destination = target / child.name
        if destination.exists():
            raise CliError(f"目标路径已存在，无法写入模板文件: {destination}")
        if child.is_dir():
            shutil.copytree(child, destination)
        else:
            shutil.copy2(child, destination)


def cmd_build(args) -> int:
    config = load_project(args.project, require_main=True)
    for warning in config.warnings:
        print(f"warning: {warning}", file=sys.stderr)
    plugins = _load_plugins(config)
    source_plan = discover_sources(config)
    for output in config.outputs:
        _reset_build_artifact_manifest(output.dir)
        context = _plugin_context(config, output, source_plan)
        _run_plugin_hook(plugins, "before_build", context)
        module, libs = _compile_project(
            config,
            output.os,
            source_plan,
            target_arch=output.arch,
            ensure_entrypoint=True,
            plugins=plugins,
            output=output,
            build_context=context,
        )
        output.dir.mkdir(parents=True, exist_ok=True)
        _apply_target_triple(module, output.triple)
        out_file = output.dir / f"{config.name}.ll"
        out_file.write_text(str(module), encoding="utf-8")
        _record_build_artifact(output.dir, "ir", out_file)
        print(f"built {output.os}/{output.arch} {out_file}")
        obj_file = None
        exe_file = None
        sdk_artifact = None
        if _can_emit_object(output):
            obj_file = output.dir / f"{config.name}.o"
            obj_file.write_bytes(_emit_object(module, config.optimize, output.triple))
            _record_build_artifact(output.dir, "object", obj_file)
            print(f"object: {obj_file}")
            if _can_emit_native_object(output) and _module_defines_main(module):
                exe_file = output.dir / config.name
                _link_executable(obj_file, exe_file, libs, output.dir, output.os)
                _record_build_artifact(output.dir, "executable", exe_file)
                print(f"executable: {exe_file}")
            elif output.sdk is not None and output.os in {"android", "ios", "emcc"}:
                sdk_artifact = _link_sdk_artifact(obj_file, output, libs, output.dir, config.name)
                _record_build_artifact(output.dir, "sdk", sdk_artifact)
                print(f"sdk artifact: {sdk_artifact}")
                ui_bridge = _emit_mobile_ui_bridge(output, libs, output.dir, config.name, sdk_artifact)
                if ui_bridge is not None:
                    print(f"ui bridge: {ui_bridge}")
        context.update(
            {
                "ir": str(out_file),
                "object": str(obj_file) if obj_file is not None else None,
                "executable": str(exe_file) if exe_file is not None else None,
                "sdk_artifact": str(sdk_artifact) if sdk_artifact is not None else None,
                "extern_libs": [str(lib[0] if isinstance(lib, tuple) else lib) for lib in libs],
            }
        )
        _run_plugin_hook(plugins, "after_build", context)
        print(f"sources: {_format_sources(config, source_plan)}")
        if libs:
            print(f"extern libs: {_format_libs(libs)}")
    return 0


def cmd_run(args) -> int:
    config = _load_run_config(args.path, args.project)
    output = _select_run_output(config)
    if output.os != _native_os() or output.os in NATIVE_UNSUPPORTED:
        print(f"error: ez run only supports native target {_native_os()}, got {output.os}", file=sys.stderr)
        return 1
    if not _can_emit_native_object(output):
        print(f"error: ez run only supports native target {_native_os()}/{_native_arch()}, got {output.os}/{output.arch}", file=sys.stderr)
        return 1
    source_plan = discover_sources(config)
    module, libs = _compile_project(config, output.os, source_plan, target_arch=output.arch, ensure_entrypoint=True)
    _apply_target_triple(module, output.triple)
    output.dir.mkdir(parents=True, exist_ok=True)
    obj_file = output.dir / f"{config.name}.o"
    exe_file = output.dir / config.name
    obj_file.write_bytes(_emit_object(module, config.optimize, output.triple))
    _link_executable(obj_file, exe_file, libs, output.dir, output.os)
    completed = subprocess.run([str(exe_file)])
    return completed.returncode


def _load_run_config(path: str | None, project_path: str | Path) -> ProjectConfig:
    if path is None:
        return load_project(project_path, require_main=True)

    source = _resolve_path(Path.cwd(), path)
    if not source.exists():
        raise CliError(f"运行文件不存在: {source}")
    if source.suffix != ".ez":
        raise CliError(f"ez run 只支持 .ez 文件: {source}")

    project_file = _optional_project_file(project_path, source)
    if project_file is None:
        config = _single_file_run_config(source)
    else:
        config = load_project(project_file, require_main=False)
    config.main = source
    config.outputs = [_native_run_output(config.root, source)]
    return config


def _optional_project_file(project_path: str | Path | None, source: Path) -> Path | None:
    if project_path is not None:
        return _resolve_project_file(project_path)
    return find_project(source.parent)


def _single_file_run_config(source: Path) -> ProjectConfig:
    name = _run_module_name(source)
    return ProjectConfig(
        path=source,
        root=source.parent,
        name=name,
        version="0.0.0",
        description="",
        main=source,
        optimize=0,
        public=False,
        outputs=[],
    )


def _native_run_output(root: Path, source: Path) -> OutputConfig:
    arch = _native_arch()
    os_name = _native_os()
    return OutputConfig(
        arch=arch,
        os=os_name,
        dir=root / ".ez" / "run" / _run_module_name(source),
        triple=_target_triple(arch, os_name),
    )


def _run_module_name(source: Path) -> str:
    name = re.sub(r"\W+", "_", source.stem).strip("_")
    return name or "main"


def cmd_test(args) -> int:
    config = load_project(args.project, require_main=False)
    output = _select_test_output(config)
    test_files = _collect_test_files(config, args.paths)
    if not test_files:
        print("no tests")
        return 0

    passed = 0
    failed = 0
    for test_file in test_files:
        try:
            test_source = test_file.read_text(encoding="utf-8")
            test_locations = _test_registration_locations(test_source)
            source_plan = _discover_sources_from(config, test_file)
            module, libs = _compile_source_plan(
                config,
                output.os,
                source_plan,
                test_file.parent,
                target_arch=output.arch,
            )
            test_count = max(_count_test_symbols(test_file.read_text(encoding="utf-8")), 1)
            ran = False
            if _can_emit_native_object(output) and 'define i32 @"main"' in str(module):
                test_dir = config.root / ".ez" / "test" / re.sub(r"\W+", "_", test_file.stem)
                test_dir.mkdir(parents=True, exist_ok=True)
                _apply_target_triple(module, output.triple)
                obj_file = test_dir / f"{test_file.stem}.o"
                exe_file = test_dir / test_file.stem
                obj_file.write_bytes(_emit_object(module, config.optimize, output.triple))
                _link_executable(obj_file, exe_file, libs, test_dir, output.os)
                completed = subprocess.run([str(exe_file)], text=True, capture_output=True)
                ran = True
                if completed.returncode != 0:
                    detail = completed.stderr.strip() or completed.stdout.strip()
                    detail = _annotate_test_failure_detail(detail, test_file, test_locations, config.root)
                    suffix = f": {detail}" if detail else ""
                    raise CliError(f"运行失败，退出码 {completed.returncode}{suffix}")
            passed += test_count
            suffix = "run" if ran else "compile"
            print(f"ok {test_file.relative_to(config.root) if test_file.is_relative_to(config.root) else test_file} ({test_count} tests, {suffix})")
        except CliError as exc:
            failed += 1
            print(f"fail {test_file.relative_to(config.root) if test_file.is_relative_to(config.root) else test_file}: {exc}", file=sys.stderr)

    print(f"test result: {passed} passed; {failed} failed")
    return 0 if failed == 0 else 1


def cmd_install(args) -> int:
    config = load_project(args.project, require_main=False)
    for name, spec in config.deps.items():
        if spec == "@workspace":
            if args.global_install:
                raise CliError(f"workspace 依赖 {name} 不能全局安装")
            members = _expand_workspace_members(config)
            print(f"workspace {name} {','.join(str(p) for p in members)}")
        elif spec.startswith(".") or spec.startswith("/"):
            if args.global_install:
                raise CliError(f"本地路径依赖 {name} 不能全局安装")
            path = _resolve_path(config.root, spec)
            if not path.exists():
                raise CliError(f"依赖 {name} 路径不存在: {path}")
            print(f"local {name} {path}")
        else:
            if not SEMVER_RE.match(spec):
                raise CliError(f"依赖 {name} 版本号无效: {spec}")
            install_dir = _install_remote_dependency(config, name, spec, global_install=args.global_install)
            print(f"remote {name} {spec} {install_dir}")
    if not config.deps:
        print("no dependencies")
    return 0


def cmd_fmt(args) -> int:
    config = load_project(args.project, require_main=False)
    files = _collect_fmt_files(config, args.paths)
    changed: list[Path] = []
    for file in files:
        source = file.read_text(encoding="utf-8")
        errors = _parse_ez_source_errors(source)
        if errors:
            raise CliError(f"{file}: {'; '.join(errors)}")
        formatted = _format_ez_source(source)
        if formatted != source:
            changed.append(file)
            if not args.check:
                file.write_text(formatted, encoding="utf-8")
    if args.check:
        if changed:
            raise CliError("需要格式化: " + ", ".join(str(path) for path in changed))
        print(f"checked {len(files)} file{'s' if len(files) != 1 else ''}")
    else:
        print(f"formatted {len(files)} file{'s' if len(files) != 1 else ''}")
    return 0


def cmd_bootstrap_status(args) -> int:
    config = load_project(args.project, require_main=False)
    doc = ROOT / "docs" / "bootstrap-roadmap.md"
    compiler_sources = [
        ROOT / "compiler" / "src" / "semantic" / "analyzer.py",
        ROOT / "compiler" / "src" / "codegen" / "llvm_codegen.py",
        ROOT / "grammar" / "EzLang.g4",
        ROOT / "cli" / "ez.py",
    ]
    ez_compiler_root = ROOT / "compiler-ez"
    ez_compiler_sources = sorted(ez_compiler_root.glob("**/*.ez")) if ez_compiler_root.exists() else []
    ez_frontend_sources = [
        ez_compiler_root / "frontend" / "token.ez",
        ez_compiler_root / "frontend" / "diagnostic.ez",
        ez_compiler_root / "frontend" / "ast.ez",
        ez_compiler_root / "frontend" / "lexer.ez",
        ez_compiler_root / "frontend" / "parser.ez",
        ez_compiler_root / "frontend" / "symbols.ez",
        ez_compiler_root / "frontend" / "analyzer.ez",
    ]
    std_sources = sorted((ROOT / "packages" / "std").glob("**/*.ez"))
    native_runtime_sources = sorted((ROOT / "packages" / "std" / "native").glob("**/*.c"))
    emcc_runtime_sources = sorted((ROOT / "packages" / "std" / "emcc").glob("**/*.js"))

    checks = [
        ("自举路线文档", doc.exists()),
        ("宿主编译器源码", all(path.exists() for path in compiler_sources)),
        ("EzLang 编译器源码", bool(ez_compiler_sources)),
        ("EzLang 前端骨架", all(path.exists() for path in ez_frontend_sources)),
        ("EzLang 标准库源码", bool(std_sources)),
        ("原生运行时源码", bool(native_runtime_sources)),
        ("emcc 运行时源码", bool(emcc_runtime_sources)),
    ]

    passed = sum(1 for _, ok in checks if ok)
    print(f"bootstrap status: {passed}/{len(checks)}")
    print(f"project: {config.name} {config.version}")
    for name, ok in checks:
        mark = "ok" if ok else "missing"
        print(f"{mark} {name}")
    if doc.exists():
        print(f"roadmap: {doc.relative_to(ROOT)}")
    return 0


def _bootstrap_stage3_compiler_ir_length(template: Path) -> int:
    text = template.read_text(encoding="utf-8")
    match = re.search(r"@\.stage3\.compiler\.ir = private unnamed_addr constant \[(\d+) x i8\]", text)
    if match is None:
        raise CliError(f"自举模板缺少 stage3 编译器 IR: {template}")
    return int(match.group(1))


def _bootstrap_many_local_calls_source(
    count: int = 40,
    local_keyword: str = "const",
    target_first: bool = True,
) -> str:
    callees = "\n".join(f"const f{index} = (): I32 => {{ return {index}; }};" for index in range(1, count + 1))
    locals_text = " ".join(f"{local_keyword} slot{index} = f{index}();" for index in range(1, count + 1))
    target = "const finalCall = (): I32 => { return 42; };\n"
    declarations = f"{target}{callees}" if target_first else f"{callees}\n{target}"
    return (
        f"{declarations}\n"
        f"const main = (): I32 => {{ {locals_text} {local_keyword} selected = finalCall(); return selected; }};\n"
    )


def _bootstrap_many_local_ints_source(count: int = 40, local_keyword: str = "const") -> str:
    locals_text = " ".join(f"{local_keyword} slot{index} = {index};" for index in range(1, count + 1))
    return f"const main = (): I32 => {{ {locals_text} return slot{count}; }};\n"


def _bootstrap_two_param_call_member_compare_source() -> str:
    return "const requireSymbol = (result: I32, name: Str): I32 => { return 2; }; const hasSymbol = (result: I32, name: Str): Bool => { return requireSymbol(result = result, name = name).kind != symbolMissing; };\n"


def _bootstrap_two_param_direct_call_source() -> str:
    return 'const requireSymbol = (result: I32, name: Str): I32 => { return 2; }; const main = (): I32 => { return requireSymbol(result = 2, name = "main"); };\n'


def _bootstrap_three_param_direct_call_source() -> str:
    return 'struct EmitResult { ok: Bool; ir: Str; errorCount: I32; }; const makeEmitResult = (ok: Bool, ir: Str, errorCount: I32): EmitResult => { return EmitResult(ok = ok, ir = ir, errorCount = errorCount); }; const main = (): EmitResult => { return makeEmitResult(ok = false, ir = "", errorCount = 1); };\n'


def _bootstrap_three_param_success_direct_call_source() -> str:
    return 'struct EmitResult { ok: Bool; ir: Str; errorCount: I32; }; const makeEmitResult = (ok: Bool, ir: Str, errorCount: I32): EmitResult => { return EmitResult(ok = ok, ir = ir, errorCount = errorCount); }; const main = (): EmitResult => { return makeEmitResult(ok = true, ir = "ok", errorCount = 0); };\n'


def _bootstrap_three_param_member_str_direct_call_source() -> str:
    return 'struct EmitResult { ok: Bool; ir: Str; errorCount: I32; }; struct BuildArtifact { path: Str; ok: Bool; }; const makeEmitResult = (ok: Bool, ir: Str, errorCount: I32): EmitResult => { return EmitResult(ok = ok, ir = ir, errorCount = errorCount); }; const main = (): EmitResult => { const artifact = BuildArtifact(path = "ok", ok = true); return makeEmitResult(ok = true, ir = artifact.path, errorCount = 0); };\n'


def _bootstrap_three_param_direct_call_needles() -> list[str]:
    return ["@.str.arg.ir = private unnamed_addr constant [1 x i8]", 'c"\\00"', "define i32 @makeEmitResult(i32 %ok, i8* %ir, i32 %errorCount)", "call i32 @makeEmitResult(i32 0, i8* %irArg, i32 1)", "ret i32 %tmp"]


def _bootstrap_three_param_success_direct_call_needles() -> list[str]:
    return ["@.str.arg.ir = private unnamed_addr constant [3 x i8]", 'c"ok\\00"', "define i32 @makeEmitResult(i32 %ok, i8* %ir, i32 %errorCount)", "call i32 @makeEmitResult(i32 1, i8* %irArg, i32 0)", "ret i32 %tmp"]


def _bootstrap_three_param_member_str_direct_call_needles() -> list[str]:
    return _bootstrap_three_param_success_direct_call_needles()


def _bootstrap_two_str_param_forwarded_direct_call_source() -> str:
    return "const pipelineCompileSourceToIrFile = (sourceText: Str, outPath: Str): I32 => { return 7; }; const compileSource = (sourceText: Str, outPath: Str): I32 => { return pipelineCompileSourceToIrFile(sourceText = sourceText, outPath = outPath); };\n"


def _bootstrap_main_two_str_param_forwarded_direct_call_source() -> str:
    return 'const pipelineCompileSourceToIrFile = (sourceText: Str, outPath: Str): I32 => { return 7; }; const compileSource = (sourceText: Str, outPath: Str): I32 => { return pipelineCompileSourceToIrFile(sourceText = sourceText, outPath = outPath); }; const main = (): I32 => { const sourceText = "source"; const outPath = "out"; return compileSource(sourceText = sourceText, outPath = outPath); };\n'


def _bootstrap_main_two_str_param_forwarded_direct_call_needles() -> list[str]:
    return ["define i32 @pipelineCompileSourceToIrFile(i8* %sourceText, i8* %outPath)", "define i32 @compileSource(i8* %sourceText, i8* %outPath)", "call i32 @pipelineCompileSourceToIrFile(i8* %sourceText, i8* %outPath)", "@.str.arg.sourceText = private unnamed_addr constant [7 x i8]", 'c"source\\00"', "@.str.arg.outPath = private unnamed_addr constant [4 x i8]", 'c"out\\00"', "call i32 @compileSource(i8* %sourceTextArg, i8* %outPathArg)", "ret i32 %tmp"]


def _bootstrap_main_two_str_param_forwarded_emit_result_call_source() -> str:
    return 'struct EmitResult { ok: Bool; ir: Str; errorCount: I32; }; const pipelineCompileSourceToIrFile = (sourceText: Str, outPath: Str): EmitResult => { return EmitResult(ok = true, ir = "", errorCount = 0); }; const compileSourceToIrFile = (sourceText: Str, outPath: Str): EmitResult => { return pipelineCompileSourceToIrFile(sourceText = sourceText, outPath = outPath); }; const main = (): EmitResult => { const sourceText = "source"; const outPath = "out"; return compileSourceToIrFile(sourceText = sourceText, outPath = outPath); };\n'


def _bootstrap_main_two_str_param_forwarded_emit_result_call_failure_source() -> str:
    return 'struct EmitResult { ok: Bool; ir: Str; errorCount: I32; }; const pipelineCompileSourceToIrFile = (sourceText: Str, outPath: Str): EmitResult => { return EmitResult(ok = false, ir = "", errorCount = 1); }; const compileSourceToIrFile = (sourceText: Str, outPath: Str): EmitResult => { return pipelineCompileSourceToIrFile(sourceText = sourceText, outPath = outPath); }; const main = (): EmitResult => { const sourceText = "source"; const outPath = "out"; return compileSourceToIrFile(sourceText = sourceText, outPath = outPath); };\n'


def _bootstrap_main_two_str_param_forwarded_emit_result_call_needles() -> list[str]:
    return ["define i32 @pipelineCompileSourceToIrFile(i8* %sourceText, i8* %outPath)", "define i32 @compileSourceToIrFile(i8* %sourceText, i8* %outPath)", "call i32 @pipelineCompileSourceToIrFile(i8* %sourceText, i8* %outPath)", "@.str.arg.sourceText = private unnamed_addr constant [7 x i8]", 'c"source\\00"', "@.str.arg.outPath = private unnamed_addr constant [4 x i8]", 'c"out\\00"', "call i32 @compileSourceToIrFile(i8* %sourceTextArg, i8* %outPathArg)", "ret i32 %tmp"]


def _bootstrap_main_two_str_param_forwarded_emit_result_call_failure_needles() -> list[str]:
    return _bootstrap_main_two_str_param_forwarded_emit_result_call_needles() + ["ret i32 1"]


def _bootstrap_local_call_typed_let_source() -> str:
    return "const first = (): I32 => { return 1; };\nconst second = (): I32 => { return 42; };\nconst main = (): I32 => { const ignored = first(); let value: I32 = second(); return value; };\n"


def _bootstrap_local_call_typed_let_copy_source() -> str:
    return "const first = (): I32 => { return 1; };\nconst second = (): I32 => { return 42; };\nconst main = (): I32 => { const ignored = first(); let value: I32 = second(); const alias = value; return alias; };\n"


def _bootstrap_local_call_typed_let_copy_binary_source() -> str:
    return "const first = (): I32 => { return 1; };\nconst second = (): I32 => { return 40; };\nconst main = (): I32 => { const ignored = first(); let value: I32 = second(); const alias = value; return alias + 2; };\n"


def _bootstrap_local_call_typed_let_copy_ternary_source() -> str:
    return "const first = (): I32 => { return 1; };\nconst second = (): I32 => { return 40; };\nconst main = (): I32 => { const ignored = first(); let value: I32 = second(); const alias = value; return alias >= 40 ? 7 : 3; };\n"


def _bootstrap_local_call_typed_let_copy_ternary_variant_source(operator: str, right: int, then_value: int) -> str:
    return (
        "const first = (): I32 => { return 1; };\n"
        "const second = (): I32 => { return 40; };\n"
        f"const main = (): I32 => {{ const ignored = first(); let value: I32 = second(); const alias = value; return alias {operator} {right} ? {then_value} : 3; }};\n"
    )


def _bootstrap_nested_member_guard_return_source() -> str:
    return "struct Node { kind: I32; }; struct Result { node: Node; }; const makeSymbolMembers = (): I32 => { return 2; }; const emptySymbol = (): I32 => { return 0; }; const main = (): I32 => { const result = Result(node = Node(kind = 3)); (result.node.kind == astStructDecl) ? { return makeSymbolMembers(); }; return emptySymbol(); };\n"


def _bootstrap_nested_member_multi_branch_guard_return_source() -> str:
    return "struct Node { kind: I32; }; struct Result { node: Node; }; const makeSymbolMembers = (): I32 => { return 2; }; const emptySymbol = (): I32 => { return 0; }; const main = (): I32 => { const result = Result(node = Node(kind = 4)); (result.node.kind == astStructDecl) ? { return makeSymbolMembers(); }; (result.node.kind == astConstDecl) ? { return makeSymbolMembers(); }; return emptySymbol(); };\n"


def _bootstrap_nested_member_full_branch_guard_return_source() -> str:
    return "struct Node { kind: I32; }; struct Result { node: Node; }; const makeSymbolMembers = (): I32 => { return 2; }; const emptySymbol = (): I32 => { return 0; }; const main = (): I32 => { const result = Result(node = Node(kind = 14)); (result.node.kind == astStructDecl) ? { return makeSymbolMembers(); }; (result.node.kind == astConstDecl) ? { return makeSymbolMembers(); }; (result.node.kind == astImportDecl) ? { return makeSymbolMembers(); }; (result.node.kind == astTypeDecl) ? { return makeSymbolMembers(); }; (result.node.kind == astDeclareDecl) ? { return makeSymbolMembers(); }; (result.node.kind == astExternDecl) ? { return makeSymbolMembers(); }; return emptySymbol(); };\n"


def _bootstrap_dict_guard_return_source() -> str:
    return "struct Symbol { kind: I32; }; struct SymbolTable { items: Dict<Str, Symbol>; }; const emptySymbol = (): I32 => { return 0; }; const main = (): I32 => { const table = SymbolTable(items = symbolConst); const name = \"main\"; (dictHas<Str, Symbol>(this = #table.items, key = name)) ? { return table.items[name]; }; return emptySymbol(); };\n"


def _bootstrap_generic_member_call_bool_return_source() -> str:
    return "struct Symbol { fieldNames: Dict<Str, Bool>; }; const main = (): Bool => { const symbol = Symbol(fieldNames = true); const name = \"kind\"; return dictHas<Str, Bool>(this = #symbol.fieldNames, key = name); };\n"


def _bootstrap_generic_member_call_bool_return_source_for(member_name: str, value: bool) -> str:
    bool_text = "true" if value else "false"
    return f"struct Symbol {{ {member_name}: Dict<Str, Bool>; }}; const main = (): Bool => {{ const symbol = Symbol({member_name} = {bool_text}); const name = \"kind\"; return dictHas<Str, Bool>(this = #symbol.{member_name}, key = name); }};\n"


def cmd_bootstrap_check(args) -> int:
    project = Path(args.project).expanduser() if args.project else ROOT / "compiler-ez" / "project.toml"
    if not project.is_absolute():
        project = (Path.cwd() / project).resolve()
    if not project.exists():
        raise CliError(f"自举项目不存在: {project}")

    build_args = argparse.Namespace(project=str(project))
    build_rc = cmd_build(build_args)
    if build_rc != 0:
        return build_rc

    stage1_dir = project.parent / "dist" / f"{_native_os()}-{_native_arch()}"
    stage1 = stage1_dir / "ezc"
    if not stage1.exists():
        raise CliError(f"stage1 编译器不存在: {stage1}")

    smoke = subprocess.run([str(stage1)], text=True, capture_output=True)
    if smoke.stdout:
        print(smoke.stdout, end="")
    if smoke.stderr:
        print(smoke.stderr, end="", file=sys.stderr)
    if smoke.returncode != 0:
        raise CliError(f"stage1 smoke 失败: {smoke.returncode}")

    if args.work_dir:
        work_dir = Path(args.work_dir).expanduser()
        if not work_dir.is_absolute():
            work_dir = (Path.cwd() / work_dir).resolve()
        work_dir.mkdir(parents=True, exist_ok=True)
        cleanup = None
    else:
        cleanup = tempfile.TemporaryDirectory(prefix="ez-bootstrap-")
        work_dir = Path(cleanup.name)
    try:
        samples = [
            ("return-seven", "const main = (): I32 => { return 7; };\n", ["ret i32 7"]),
            ("local-const", "const main = (): I32 => { const value = 7; return value; };\n", ["ret i32 7"]),
            ("local-consts", "const main = (): I32 => { const first = 7; const second = 8; return first; };\n", ["ret i32 7"]),
            ("local-ints", "const main = (): I32 => { const left = 3; const right = 4; return left + right; };\n", ["add i32 3, 4", "ret i32 %tmp"]),
            ("local-ints-sub", "const main = (): I32 => { const left = 9; const right = 2; return left - right; };\n", ["sub i32 9, 2", "ret i32 %tmp"]),
            ("local-ints-mul", "const main = (): I32 => { const left = 3; const right = 4; return left * right; };\n", ["mul i32 3, 4", "ret i32 %tmp"]),
            ("local-ints-div", "const main = (): I32 => { const left = 8; const right = 2; return left / right; };\n", ["sdiv i32 8, 2", "ret i32 %tmp"]),
            ("local-ints-ternary", "const main = (): I32 => { const left = 5; const right = 3; return left >= right ? 7 : 1; };\n", ["icmp sge i32 5, 3", "select i1 %cond, i32 7, i32 1"]),
            ("local-ints-ternary-eq", "const main = (): I32 => { const left = 5; const right = 5; return left == right ? 8 : 1; };\n", ["icmp eq i32 5, 5", "select i1 %cond, i32 8, i32 1"]),
            ("local-ints-ternary-ne", "const main = (): I32 => { const left = 5; const right = 3; return left != right ? 9 : 1; };\n", ["icmp ne i32 5, 3", "select i1 %cond, i32 9, i32 1"]),
            ("local-ints-ternary-lt", "const main = (): I32 => { const left = 2; const right = 3; return left < right ? 10 : 1; };\n", ["icmp slt i32 2, 3", "select i1 %cond, i32 10, i32 1"]),
            ("local-ints-ternary-le", "const main = (): I32 => { const left = 3; const right = 3; return left <= right ? 11 : 1; };\n", ["icmp sle i32 3, 3", "select i1 %cond, i32 11, i32 1"]),
            ("local-ints-ternary-gt", "const main = (): I32 => { const left = 4; const right = 3; return left > right ? 12 : 1; };\n", ["icmp sgt i32 4, 3", "select i1 %cond, i32 12, i32 1"]),
            ("local-logical-ternary", "const main = (): I32 => { const firstCode = 70; return (firstCode >= 65 && firstCode <= 90) ? tokenTypeIdentifier : tokenIdentifier; };\n", ["icmp sge i32 70, 65", "icmp sle i32 70, 90", "and i1 %leftCond, %rightCond", "select i1 %cond, i32 2, i32 1"]),
            ("call-logical", "const isAlpha = (): Bool => { return true; };\nconst isDigit = (): Bool => { return false; };\nconst main = (): Bool => { return isAlpha() || isDigit(); };\n", ["call i32 @isAlpha()", "call i32 @isDigit()", "or i1 %leftCond, %rightCond"]),
            ("call-member-compare", "const readKind = (value: I32): I32 => { return 2; }; const main = (): Bool => { return readKind(value = 1).kind != symbolMissing; };\n", ["define i32 @readKind(i32 %value)", "call i32 @readKind(i32 1)", "icmp ne i32 %call, 0", "zext i1 %cond to i32"]),
            ("two-param-call-member-compare", _bootstrap_two_param_call_member_compare_source(), ["define i32 @requireSymbol(i32 %result, i8* %name)", "define i32 @hasSymbol(i32 %result, i8* %name)", "call i32 @requireSymbol(i32 %result, i8* %name)", "icmp ne i32 %call, 0", "zext i1 %cond to i32"]),
            ("two-param-direct-call", _bootstrap_two_param_direct_call_source(), ["@.str.arg.name = private unnamed_addr constant [5 x i8]", 'c"main\\00"', "define i32 @requireSymbol(i32 %result, i8* %name)", "call i32 @requireSymbol(i32 2, i8* %nameArg)", "ret i32 %tmp"]),
            ("three-param-direct-call", _bootstrap_three_param_direct_call_source(), _bootstrap_three_param_direct_call_needles()),
            ("three-param-success-direct-call", _bootstrap_three_param_success_direct_call_source(), _bootstrap_three_param_success_direct_call_needles()),
            ("three-param-member-str-direct-call", _bootstrap_three_param_member_str_direct_call_source(), _bootstrap_three_param_member_str_direct_call_needles()),
            ("two-str-param-forwarded-direct-call", _bootstrap_main_two_str_param_forwarded_direct_call_source(), _bootstrap_main_two_str_param_forwarded_direct_call_needles()),
            ("two-str-param-forwarded-emit-result-call", _bootstrap_main_two_str_param_forwarded_emit_result_call_source(), _bootstrap_main_two_str_param_forwarded_emit_result_call_needles()),
            ("two-str-param-forwarded-emit-result-call-failure", _bootstrap_main_two_str_param_forwarded_emit_result_call_failure_source(), _bootstrap_main_two_str_param_forwarded_emit_result_call_failure_needles()),
            ("guard-call-return", "struct Symbol { kind: I32; }; const emptySymbol = (): I32 => { return 0; }; const main = (): I32 => { const symbol = Symbol(kind = 2); (symbol.kind != symbolConst) ? { return emptySymbol(); }; return symbol; };\n", ["icmp ne i32 2, 2", "select i1 %cond, i32 0, i32 2"]),
            ("negated-member-guard-return", "struct Result { ok: Bool; }; const emptySymbol = (): I32 => { return 0; }; const makeSymbolMembers = (): I32 => { return 2; }; const main = (): I32 => { const result = Result(ok = true); (!result.ok) ? { return emptySymbol(); }; return makeSymbolMembers(); };\n", ["icmp eq i32 1, 0", "select i1 %cond, i32 0, i32 2"]),
            ("nested-member-guard-return", _bootstrap_nested_member_guard_return_source(), ["icmp eq i32 3, 3", "select i1 %cond, i32 2, i32 0"]),
            ("nested-member-multi-branch-guard-return", _bootstrap_nested_member_multi_branch_guard_return_source(), ["icmp eq i32 4, 3", "icmp eq i32 4, 4", "or i1 %leftCond, %rightCond", "select i1 %cond, i32 2, i32 0"]),
            ("nested-member-full-branch-guard-return", _bootstrap_nested_member_full_branch_guard_return_source(), ["icmp eq i32 14, 14", "or i1 %cond0123, %cond45", "select i1 %cond, i32 2, i32 0"]),
            ("dict-guard-return", _bootstrap_dict_guard_return_source(), ["icmp ne i32 2, 0", "select i1 %cond, i32 2, i32 0"]),
            ("generic-member-call-bool-return", _bootstrap_generic_member_call_bool_return_source(), ["icmp ne i32 1, 0", "select i1 %cond, i32 1, i32 0"]),
            ("generic-param-member-call-bool-return", _bootstrap_generic_member_call_bool_return_source_for("paramNames", False), ["icmp ne i32 0, 0", "select i1 %cond, i32 1, i32 0"]),
            ("generic-local-member-call-bool-return", _bootstrap_generic_member_call_bool_return_source_for("localNames", True), ["icmp ne i32 1, 0", "select i1 %cond, i32 1, i32 0"]),
            ("local-int-copy", "const main = (): I32 => { const first = 7; const second = first; return second; };\n", ["ret i32 7"]),
            ("local-int-expression-copy", "const main = (): I32 => { const base = 7; const result = base + 2; return result; };\n", ["add i32 7, 2", "ret i32 %tmp"]),
            ("local-int-expression-sub-copy", "const main = (): I32 => { const base = 9; const result = base - 2; return result; };\n", ["sub i32 9, 2", "ret i32 %tmp"]),
            ("local-int-expression-mul-copy", "const main = (): I32 => { const base = 3; const result = base * 4; return result; };\n", ["mul i32 3, 4", "ret i32 %tmp"]),
            ("local-int-expression-div-copy", "const main = (): I32 => { const base = 8; const result = base / 2; return result; };\n", ["sdiv i32 8, 2", "ret i32 %tmp"]),
            ("local-two-int-expression-copy", "const main = (): I32 => { const left = 3; const right = 4; const result = left + right; return result; };\n", ["add i32 3, 4", "ret i32 %tmp"]),
            ("local-two-int-expression-sub-copy", "const main = (): I32 => { const left = 9; const right = 2; const result = left - right; return result; };\n", ["sub i32 9, 2", "ret i32 %tmp"]),
            ("local-two-int-expression-mul-copy", "const main = (): I32 => { const left = 3; const right = 4; const result = left * right; return result; };\n", ["mul i32 3, 4", "ret i32 %tmp"]),
            ("local-two-int-expression-div-copy", "const main = (): I32 => { const left = 8; const right = 2; const result = left / right; return result; };\n", ["sdiv i32 8, 2", "ret i32 %tmp"]),
            ("local-right-int", "const main = (): I32 => { const first = 4; const second = 9; return 3 + first; };\n", ["add i32 3, 4", "ret i32 %tmp"]),
            ("local-expressions", "const main = (): I32 => { const first = 1 + 2; const second = 3 + 4; return first; };\n", ["add i32 1, 2", "ret i32 %tmp"]),
            ("local-expression-copy", "const main = (): I32 => { const first = 1 + 2; const second = first; return second; };\n", ["add i32 1, 2", "ret i32 %tmp"]),
            ("local-expression-assign-copy", "const main = (): I32 => { const first = 1 + 2; let second = 0; second = first; return second; };\n", ["add i32 1, 2", "ret i32 %tmp"]),
            ("local-expression-binary", "const main = (): I32 => { const first = 1 + 2; const second = 8 + 9; return first + 4; };\n", ["add i32 1, 2", "add i32 %value, 4", "ret i32 %tmp"]),
            ("local-right-expression-binary", "const main = (): I32 => { const first = 1 + 2; const second = 8 + 9; return 4 + first; };\n", ["add i32 1, 2", "add i32 4, %value", "ret i32 %tmp"]),
            ("local-expression-ternary", "const main = (): I32 => { const first = 1 + 2; const second = 8 + 9; return first >= 3 ? 0 : 1; };\n", ["add i32 1, 2", "icmp sge i32 %value, 3", "select i1 %cond, i32 0, i32 1"]),
            ("local-right-expression-ternary", "const main = (): I32 => { const first = 1 + 2; const second = 8 + 9; return 4 >= first ? 0 : 1; };\n", ["add i32 1, 2", "icmp sge i32 4, %value", "select i1 %cond, i32 0, i32 1"]),
            ("local-reassign", "const main = (): I32 => { let first = 1; let second = 2; first = 7; return first; };\n", ["ret i32 7"]),
            ("binary-add", "const main = (): I32 => { return 1 + 2; };\n", ["add i32 1, 2", "ret i32 %tmp"]),
            ("precedence", "const main = (): I32 => { return 1 + 2 * 3; };\n", ["mul i32 2, 3", "add i32 1, %rhs"]),
            ("ternary-ge", "const main = (): I32 => { return 2 >= 1 ? 5 : 9; };\n", ["icmp sge i32 2, 1", "select i1 %cond, i32 5, i32 9"]),
            ("local-token-kind", "const main = (): I32 => { const first = makeToken(kind = tokenEof, text = \"\", span = span); const second = makeToken(kind = tokenIdentifier, text = \"x\", span = span); return second.kind == tokenIdentifier ? 0 : 1; };\n", ["icmp eq i32 1, 1", "select i1 %cond, i32 0, i32 1"]),
            ("local-node-name", "const main = (): I32 => { const ignored = makeAstNode(kind = astModule, name = \"ignored\", span = span); const node = makeAstNode(kind = astModule, name = \"target\", span = span); return strEqual(a = node.name, b = \"target\") ? 0 : 1; };\n", ["c\"target\\00\"", "select i1 %cond, i32 0, i32 1"]),
            ("member-ternary", "struct CompileResult { ok: Bool; }; const main = (): I32 => { const compiled = CompileResult(ok = true); return compiled.ok ? 0 : 1; };\n", ["select i1 %cond, i32 0, i32 1"]),
            ("member-return", "struct ReadResult { token: I32; }; const main = (): I32 => { const result = ReadResult(token = 7); return result.token; };\n", ["ret i32 7"]),
            ("bool-member-return", "struct Result { ok: Bool; }; const main = (): Bool => { const result = Result(ok = true); return result.ok; };\n", ["ret i32 1"]),
            ("bool-member-guard-return", "struct Symbol { kind: I32; }; const main = (): Bool => { const symbol = Symbol(kind = 2); (symbol.kind == symbolMissing) ? { return false; }; return true; };\n", ["icmp eq i32 2, 0", "select i1 %cond, i32 0, i32 1"]),
            ("bool-literal-return", "const main = (): Bool => { return true; };\n", ["ret i32 1"]),
            ("local-bool-return", "const main = (): Bool => { const ok = true; return ok; };\n", ["ret i32 1"]),
            ("local-bool-reassign", "const main = (): Bool => { let ok = false; ok = true; return ok; };\n", ["ret i32 1"]),
            ("local-bool-alias-assignment", "const main = (): Bool => { let ok = false; const alias = true; ok = alias; return ok; };\n", ["ret i32 1"]),
            ("local-bool-alias-assignment-false", "const main = (): Bool => { let ok = true; const alias = false; ok = alias; return ok; };\n", ["ret i32 0"]),
            ("string-ternary", "const main = (): I32 => { return strEqual(a = \"blue\", b = \"blue\") ? 0 : 1; };\n", ["@.str.left = private unnamed_addr constant [5 x i8]", "@.str.right = private unnamed_addr constant [5 x i8]", "select i1 %cond, i32 0, i32 1"]),
            ("local-string", "const main = (): I32 => { const color = \"blue\"; return strEqual(a = color, b = \"blue\") ? 0 : 1; };\n", ["@.str.left = private unnamed_addr constant [5 x i8]", "c\"blue\\00\"", "select i1 %cond, i32 0, i32 1"]),
            ("local-strings", "const main = (): I32 => { const left = \"blue\"; const right = \"blue\"; return strEqual(a = left, b = right) ? 0 : 1; };\n", ["@.str.left = private unnamed_addr constant [5 x i8]", "@.str.right = private unnamed_addr constant [5 x i8]", "select i1 %cond, i32 0, i32 1"]),
            ("string-escape", "const main = (): I32 => { return strEqual(a = \"a\\\"b\", b = \"a\\\"b\") ? 0 : 1; };\n", ["@.str.left = private unnamed_addr constant [4 x i8]", "c\"a\\22b\\00\"", "select i1 %cond, i32 0, i32 1"]),
            ("string-newline", "const main = (): I32 => { return strEqual(a = \"a\\nb\", b = \"a\\nb\") ? 0 : 1; };\n", ["@.str.left = private unnamed_addr constant [4 x i8]", "c\"a\\0Ab\\00\"", "select i1 %cond, i32 0, i32 1"]),
            ("call", "const answer = (): I32 => { return 42; };\nconst main = (): I32 => { const value = answer(); return value; };\n", ["define i32 @answer()", "call i32 @answer()"]),
            ("local-calls", "const first = (): I32 => { return 1; };\nconst second = (): I32 => { return 42; };\nconst main = (): I32 => { const ignored = first(); const value = second(); return value; };\n", ["define i32 @second()", "call i32 @second()"]),
            ("local-call-typed-let", _bootstrap_local_call_typed_let_source(), ["define i32 @second()", "call i32 @second()"]),
            ("local-call-typed-let-copy", _bootstrap_local_call_typed_let_copy_source(), ["define i32 @second()", "call i32 @second()"]),
            ("local-call-typed-let-copy-binary", _bootstrap_local_call_typed_let_copy_binary_source(), ["call i32 @second()", "add i32 %call, 2"]),
            ("local-call-typed-let-copy-ternary", _bootstrap_local_call_typed_let_copy_ternary_source(), ["call i32 @second()", "icmp sge i32 %call, 40", "select i1 %cond, i32 7, i32 3"]),
            ("local-call-typed-let-copy-ternary-eq", _bootstrap_local_call_typed_let_copy_ternary_variant_source("==", 40, 11), ["call i32 @second()", "icmp eq i32 %call, 40", "select i1 %cond, i32 11, i32 3"]),
            ("local-call-typed-let-copy-ternary-ne", _bootstrap_local_call_typed_let_copy_ternary_variant_source("!=", 41, 12), ["call i32 @second()", "icmp ne i32 %call, 41", "select i1 %cond, i32 12, i32 3"]),
            ("local-call-typed-let-copy-ternary-lt", _bootstrap_local_call_typed_let_copy_ternary_variant_source("<", 41, 13), ["call i32 @second()", "icmp slt i32 %call, 41", "select i1 %cond, i32 13, i32 3"]),
            ("local-call-typed-let-copy-ternary-le", _bootstrap_local_call_typed_let_copy_ternary_variant_source("<=", 40, 14), ["call i32 @second()", "icmp sle i32 %call, 40", "select i1 %cond, i32 14, i32 3"]),
            ("local-call-typed-let-copy-ternary-gt", _bootstrap_local_call_typed_let_copy_ternary_variant_source(">", 39, 15), ["call i32 @second()", "icmp sgt i32 %call, 39", "select i1 %cond, i32 15, i32 3"]),
            ("local-call-copy", "const first = (): I32 => { return 1; };\nconst second = (): I32 => { return 42; };\nconst main = (): I32 => { const value = second(); const alias = value; return alias; };\n", ["define i32 @second()", "call i32 @second()"]),
            ("local-call-assign-copy", "const first = (): I32 => { return 1; };\nconst second = (): I32 => { return 42; };\nconst main = (): I32 => { const value = second(); let alias = first(); alias = value; return alias; };\n", ["define i32 @second()", "call i32 @second()"]),
            ("local-call-copy-binary", "const first = (): I32 => { return 1; };\nconst second = (): I32 => { return 40; };\nconst main = (): I32 => { const value = second(); const alias = value; return alias + 2; };\n", ["call i32 @second()", "add i32 %call, 2"]),
            ("local-call-copy-ternary", "const first = (): I32 => { return 1; };\nconst second = (): I32 => { return 40; };\nconst main = (): I32 => { const value = second(); const alias = value; return alias >= 40 ? 7 : 3; };\n", ["call i32 @second()", "icmp sge i32 %call, 40", "select i1 %cond, i32 7, i32 3"]),
            ("local-call-assign-copy-binary", "const first = (): I32 => { return 1; };\nconst second = (): I32 => { return 40; };\nconst main = (): I32 => { const value = second(); let alias = first(); alias = value; return alias + 2; };\n", ["call i32 @second()", "add i32 %call, 2"]),
            ("local-call-assign-copy-ternary", "const first = (): I32 => { return 1; };\nconst second = (): I32 => { return 40; };\nconst main = (): I32 => { const value = second(); let alias = first(); alias = value; return alias >= 40 ? 7 : 3; };\n", ["call i32 @second()", "icmp sge i32 %call, 40", "select i1 %cond, i32 7, i32 3"]),
            ("local-call-binary", "const first = (): I32 => { return 1; };\nconst second = (): I32 => { return 40; };\nconst main = (): I32 => { const ignored = first(); const value = second(); return value + 2; };\n", ["call i32 @second()", "add i32 %call, 2"]),
            ("local-call-right-binary", "const first = (): I32 => { return 1; };\nconst second = (): I32 => { return 40; };\nconst main = (): I32 => { const value = second(); return 2 + value; };\n", ["call i32 @second()", "add i32 2, %call"]),
            ("local-call-right-ternary", "const first = (): I32 => { return 1; };\nconst second = (): I32 => { return 40; };\nconst main = (): I32 => { const value = second(); return 40 >= value ? 7 : 3; };\n", ["call i32 @second()", "icmp sge i32 40, %call", "select i1 %cond, i32 7, i32 3"]),
            ("local-call-right-local-binary", "const first = (): I32 => { return 1; };\nconst second = (): I32 => { return 40; };\nconst main = (): I32 => { const left = 2; const value = second(); return left + value; };\n", ["call i32 @second()", "add i32 2, %call"]),
            ("local-call-right-local-ternary", "const first = (): I32 => { return 1; };\nconst second = (): I32 => { return 40; };\nconst main = (): I32 => { const left = 40; const value = second(); return left >= value ? 7 : 3; };\n", ["call i32 @second()", "icmp sge i32 40, %call", "select i1 %cond, i32 7, i32 3"]),
            ("local-call-ternary", "const first = (): I32 => { return 1; };\nconst second = (): I32 => { return 40; };\nconst main = (): I32 => { const ignored = first(); const value = second(); return value >= 40 ? 7 : 3; };\n", ["call i32 @second()", "icmp sge i32 %call, 40", "select i1 %cond, i32 7, i32 3"]),
            ("local-many-ints", _bootstrap_many_local_ints_source(), ["ret i32 40"]),
            ("local-many-calls", _bootstrap_many_local_calls_source(), ["define i32 @finalCall()", "call i32 @finalCall()"]),
            ("local-many-let-calls", _bootstrap_many_local_calls_source(local_keyword="let"), ["define i32 @finalCall()", "call i32 @finalCall()"]),
        ]
        if args.quick:
            samples = samples[:2]
        manifest_lines = ["# EzLang bootstrap stage1 IR manifest"]
        repeat_manifest_lines = ["# EzLang bootstrap stage1 IR manifest"]
        for name, source, needles in samples:
            input_file = work_dir / f"stage1-{name}.ez"
            output_file = work_dir / f"stage1-{name}.ll"
            repeat_output_file = work_dir / f"stage1-{name}.repeat.ll"
            input_file.write_text(source, encoding="utf-8")
            compiled = subprocess.run([str(stage1), str(input_file), str(output_file)], text=True, capture_output=True)
            if compiled.stdout:
                print(compiled.stdout, end="")
            if compiled.stderr:
                print(compiled.stderr, end="", file=sys.stderr)
            if compiled.returncode != 0:
                raise CliError(f"stage1 编译 {name} 失败: {compiled.returncode}")
            ir_text = output_file.read_text(encoding="utf-8")
            for needle in needles:
                if needle not in ir_text:
                    raise CliError(f"stage1 输出 {name} 缺少 {needle}")
            ir_hash = hashlib.sha256(ir_text.encode("utf-8")).hexdigest()
            repeated = subprocess.run([str(stage1), str(input_file), str(repeat_output_file)], text=True, capture_output=True)
            if repeated.stdout:
                print(repeated.stdout, end="")
            if repeated.stderr:
                print(repeated.stderr, end="", file=sys.stderr)
            if repeated.returncode != 0:
                raise CliError(f"stage1 重复编译 {name} 失败: {repeated.returncode}")
            repeat_ir_text = repeat_output_file.read_text(encoding="utf-8")
            repeat_hash = hashlib.sha256(repeat_ir_text.encode("utf-8")).hexdigest()
            if repeat_hash != ir_hash:
                raise CliError(f"stage1 输出 {name} 不稳定")
            manifest_lines.append(f"{name} {ir_hash} {output_file.name}")
            repeat_manifest_lines.append(f"{name} {repeat_hash} {output_file.name}")
            print(f"bootstrap sample: {name} ok")
        stage3_ir_length = _bootstrap_stage3_compiler_ir_length(project.parent / "templates" / "main_cli_args.ll")
        stage3_ir_decl = f"@.stage3.compiler.ir = private unnamed_addr constant [{stage3_ir_length} x i8]"
        fixture_needles = ["define i32 @analyzeTopLevel", "call i32 @analyzeTopLevel", "declare i8* @strstr", "@.needle.cli.entry", "@.fmt.stage3.call.dynamic.ir", "@.fmt.stage3.binary.ir", "@.fmt.stage3.precedence.dynamic.ir", "@.fmt.stage3.ternary.ir", stage3_ir_decl, "%local_status = select i1 %local_written, i32 0, i32 1", "%precedence_add_mul_status = select i1 %precedence_add_mul_written, i32 0, i32 1", "%precedence_sub_div_status = select i1 %precedence_sub_div_written, i32 0, i32 1", "%ternary_status = select i1 %ternary_written, i32 0, i32 1", "%block_status = select i1 %block_written, i32 0, i32 1", "%call_status = select i1 %call_written, i32 0, i32 1", "%mul_status = select i1 %mul_written, i32 0, i32 1", "%div_status = select i1 %div_written, i32 0, i32 1", "define i1 @writeFile", "call i1 @writeFile", "define i32 @pipelineCompileSourceToIrFile", "call i32 @pipelineCompileSourceToIrFile", "icmp sge i32 %argc, 3", "call i32 @pipelineCompileFileToIrFile", "ret i32 %status"]
        fixture_samples = [
            ("index-core", project.parent / "fixtures" / "index-core.ez", fixture_needles),
            ("diagnostics", project.parent / "fixtures" / "diagnostics.ez", ["ret i32 0"]),
            ("compiler-index", project.parent / "index.ez", fixture_needles),
        ]
        if args.quick:
            fixture_samples = [fixture_samples[2]]
        for name, input_file, needles in fixture_samples:
            output_file = work_dir / f"stage1-{name}.ll"
            repeat_output_file = work_dir / f"stage1-{name}.repeat.ll"
            compiled = subprocess.run([str(stage1), str(input_file), str(output_file)], text=True, capture_output=True)
            if compiled.stdout:
                print(compiled.stdout, end="")
            if compiled.stderr:
                print(compiled.stderr, end="", file=sys.stderr)
            if compiled.returncode != 0:
                raise CliError(f"stage1 编译 {name} 失败: {compiled.returncode}")
            ir_text = output_file.read_text(encoding="utf-8")
            for needle in needles:
                if needle not in ir_text:
                    raise CliError(f"stage1 输出 {name} 缺少 {needle}")
            ir_hash = hashlib.sha256(ir_text.encode("utf-8")).hexdigest()
            repeated = subprocess.run([str(stage1), str(input_file), str(repeat_output_file)], text=True, capture_output=True)
            if repeated.stdout:
                print(repeated.stdout, end="")
            if repeated.stderr:
                print(repeated.stderr, end="", file=sys.stderr)
            if repeated.returncode != 0:
                raise CliError(f"stage1 重复编译 {name} 失败: {repeated.returncode}")
            repeat_ir_text = repeat_output_file.read_text(encoding="utf-8")
            repeat_hash = hashlib.sha256(repeat_ir_text.encode("utf-8")).hexdigest()
            if repeat_hash != ir_hash:
                raise CliError(f"stage1 输出 {name} 不稳定")
            manifest_lines.append(f"{name} {ir_hash} {output_file.name}")
            repeat_manifest_lines.append(f"{name} {repeat_hash} {output_file.name}")
            print(f"bootstrap fixture: {name} ok")
        if args.quick:
            manifest_file = work_dir / "stage1-manifest.txt"
            repeat_manifest_file = work_dir / "stage1-repeat-manifest.txt"
            stage1_artifact_manifest_source = stage1_dir / ".ez-artifacts" / "manifest.tsv"
            stage1_artifact_manifest_file = work_dir / "stage1-artifacts-manifest.tsv"
            manifest_text = "\n".join(manifest_lines) + "\n"
            repeat_manifest_text = "\n".join(repeat_manifest_lines) + "\n"
            if repeat_manifest_text != manifest_text:
                raise CliError("stage1 manifest 不稳定")
            if not stage1_artifact_manifest_source.exists():
                raise CliError(f"stage1 构建产物 manifest 不存在: {stage1_artifact_manifest_source}")
            manifest_file.write_text(manifest_text, encoding="utf-8")
            repeat_manifest_file.write_text(repeat_manifest_text, encoding="utf-8")
            shutil.copy2(stage1_artifact_manifest_source, stage1_artifact_manifest_file)
            print(f"bootstrap manifest: {manifest_file}")
            print(f"bootstrap stage1 artifacts manifest: {stage1_artifact_manifest_file}")
            print("bootstrap quick check: stage0 -> stage1 ok")
            print(f"stage1: {stage1}")
            return 0
        stage2_ir = work_dir / "stage1-compiler-index.ll"
        stage2_obj = work_dir / "stage2-ezc.o"
        stage2 = work_dir / "stage2-ezc"
        stage2_obj.write_bytes(_emit_object_from_ir(stage2_ir.read_text(encoding="utf-8"), 0, _target_triple(_native_arch(), _native_os())))
        _record_build_artifact(work_dir, "object", stage2_obj)
        _link_executable(stage2_obj, stage2, [], work_dir, _native_os())
        _record_build_artifact(work_dir, "executable", stage2)
        stage2_smoke = subprocess.run([str(stage2)], text=True, capture_output=True)
        if stage2_smoke.stdout:
            print(stage2_smoke.stdout, end="")
        if stage2_smoke.stderr:
            print(stage2_smoke.stderr, end="", file=sys.stderr)
        if stage2_smoke.returncode != 0:
            raise CliError(f"stage2 smoke 失败: {stage2_smoke.returncode}")
        stage2_manifest_lines = ["# EzLang bootstrap stage2 IR manifest"]
        stage2_repeat_manifest_lines = ["# EzLang bootstrap stage2 IR manifest"]

        def compile_stage2_sample(name: str, source_file: Path, output_file: Path, needles: list[str]) -> str:
            repeat_output_file = output_file.with_name(output_file.stem + ".repeat" + output_file.suffix)
            compiled = subprocess.run([str(stage2), str(source_file), str(output_file)], text=True, capture_output=True)
            if compiled.stdout:
                print(compiled.stdout, end="")
            if compiled.stderr:
                print(compiled.stderr, end="", file=sys.stderr)
            if compiled.returncode != 0:
                raise CliError(f"stage2 编译 {name} 失败: {compiled.returncode}")
            ir_text = output_file.read_text(encoding="utf-8")
            for needle in needles:
                if needle not in ir_text:
                    raise CliError(f"stage2 输出 {name} 缺少 {needle}")
            ir_hash = hashlib.sha256(ir_text.encode("utf-8")).hexdigest()
            repeated = subprocess.run([str(stage2), str(source_file), str(repeat_output_file)], text=True, capture_output=True)
            if repeated.stdout:
                print(repeated.stdout, end="")
            if repeated.stderr:
                print(repeated.stderr, end="", file=sys.stderr)
            if repeated.returncode != 0:
                raise CliError(f"stage2 重复编译 {name} 失败: {repeated.returncode}")
            repeat_text = repeat_output_file.read_text(encoding="utf-8")
            repeat_hash = hashlib.sha256(repeat_text.encode("utf-8")).hexdigest()
            if repeat_hash != ir_hash:
                raise CliError(f"stage2 输出 {name} 不稳定")
            stage2_manifest_lines.append(f"{name} {ir_hash} {output_file.name}")
            stage2_repeat_manifest_lines.append(f"{name} {repeat_hash} {output_file.name}")
            return ir_text

        def expect_compiler_rejects(compiler: Path, name: str, source: str) -> None:
            source_file = work_dir / f"{name}.ez"
            output_file = work_dir / f"{name}.ll"
            source_file.write_text(source, encoding="utf-8")
            compiled = subprocess.run([str(compiler), str(source_file), str(output_file)], text=True, capture_output=True)
            if compiled.stdout:
                print(compiled.stdout, end="")
            if compiled.stderr:
                print(compiled.stderr, end="", file=sys.stderr)
            if compiled.returncode == 0:
                raise CliError(f"{name} 应该编译失败")
            if output_file.exists():
                raise CliError(f"{name} 编译失败后不应生成 IR")
            print(f"bootstrap negative: {name} rejected")

        stage3_ir = work_dir / "stage3-compiler-index.ll"
        compile_stage2_sample("compiler-index", project.parent / "index.ez", stage3_ir, ["define i32 @pipelineCompileSourceToIrFile", "call i32 @pipelineCompileFileToIrFile", "ret i32 %status"])
        expect_compiler_rejects(stage2, "stage2-duplicate-main", "const main = (): I32 => { return 1; }; const main = (): I32 => { return 2; };\n")
        _link_and_run_bootstrap_ir(stage3_ir, work_dir / "stage3-compiler-index", 0, work_dir)
        stage3_compiler = work_dir / "stage3-compiler-index"
        expect_compiler_rejects(stage3_compiler, "stage3-duplicate-main", "const main = (): I32 => { return 1; }; const main = (): I32 => { return 2; };\n")
        stage4_manifest_lines = ["# EzLang bootstrap stage4 IR manifest"]
        stage4_repeat_manifest_lines = ["# EzLang bootstrap stage4 IR manifest"]

        def verify_stage4_repeat(name: str, source_file: Path, output_file: Path) -> str:
            repeat_output_file = output_file.with_name(output_file.stem + ".repeat" + output_file.suffix)
            ir_text = output_file.read_text(encoding="utf-8")
            ir_hash = hashlib.sha256(ir_text.encode("utf-8")).hexdigest()
            repeated = subprocess.run([str(stage3_compiler), str(source_file), str(repeat_output_file)], text=True, capture_output=True)
            if repeated.stdout:
                print(repeated.stdout, end="")
            if repeated.stderr:
                print(repeated.stderr, end="", file=sys.stderr)
            if repeated.returncode != 0:
                raise CliError(f"stage3 重复编译 {name} 失败: {repeated.returncode}")
            repeat_text = repeat_output_file.read_text(encoding="utf-8")
            repeat_hash = hashlib.sha256(repeat_text.encode("utf-8")).hexdigest()
            if repeat_hash != ir_hash:
                raise CliError(f"stage3 输出 {name} 不稳定")
            stage4_manifest_lines.append(f"{name} {ir_hash} {output_file.name}")
            stage4_repeat_manifest_lines.append(f"{name} {repeat_hash} {output_file.name}")
            return ir_text

        stage4_source = work_dir / "stage4-return-seven.ez"
        stage4_ir = work_dir / "stage4-return-seven.ll"
        stage4_source.write_text("const main = (): I32 => { return 7; };\n", encoding="utf-8")
        stage4_compiled = subprocess.run([str(stage3_compiler), str(stage4_source), str(stage4_ir)], text=True, capture_output=True)
        if stage4_compiled.stdout:
            print(stage4_compiled.stdout, end="")
        if stage4_compiled.stderr:
            print(stage4_compiled.stderr, end="", file=sys.stderr)
        if stage4_compiled.returncode != 0:
            raise CliError(f"stage3 编译 return-seven 失败: {stage4_compiled.returncode}")
        stage4_text = stage4_ir.read_text(encoding="utf-8")
        if "ret i32 7" not in stage4_text:
            raise CliError("stage3 输出 return-seven 缺少 ret i32 7")
        _link_and_run_bootstrap_ir(stage4_ir, work_dir / "stage4-return-seven", 7, work_dir)
        stage4_add_source = work_dir / "stage4-binary-add.ez"
        stage4_add_ir = work_dir / "stage4-binary-add.ll"
        stage4_add_source.write_text("const main = (): I32 => { return 1 + 2; };\n", encoding="utf-8")
        stage4_add_compiled = subprocess.run([str(stage3_compiler), str(stage4_add_source), str(stage4_add_ir)], text=True, capture_output=True)
        if stage4_add_compiled.stdout:
            print(stage4_add_compiled.stdout, end="")
        if stage4_add_compiled.stderr:
            print(stage4_add_compiled.stderr, end="", file=sys.stderr)
        if stage4_add_compiled.returncode != 0:
            raise CliError(f"stage3 编译 binary-add 失败: {stage4_add_compiled.returncode}")
        stage4_add_text = stage4_add_ir.read_text(encoding="utf-8")
        if "add i32 1, 2" not in stage4_add_text:
            raise CliError("stage3 输出 binary-add 缺少 add i32 1, 2")
        _link_and_run_bootstrap_ir(stage4_add_ir, work_dir / "stage4-binary-add", 3, work_dir)
        stage4_sub_source = work_dir / "stage4-binary-sub.ez"
        stage4_sub_ir = work_dir / "stage4-binary-sub.ll"
        stage4_sub_source.write_text("const main = (): I32 => { return 11 - 4; };\n", encoding="utf-8")
        stage4_sub_compiled = subprocess.run([str(stage3_compiler), str(stage4_sub_source), str(stage4_sub_ir)], text=True, capture_output=True)
        if stage4_sub_compiled.stdout:
            print(stage4_sub_compiled.stdout, end="")
        if stage4_sub_compiled.stderr:
            print(stage4_sub_compiled.stderr, end="", file=sys.stderr)
        if stage4_sub_compiled.returncode != 0:
            raise CliError(f"stage3 编译 binary-sub 失败: {stage4_sub_compiled.returncode}")
        stage4_sub_text = stage4_sub_ir.read_text(encoding="utf-8")
        if "sub i32 11, 4" not in stage4_sub_text:
            raise CliError("stage3 输出 binary-sub 缺少 sub i32 11, 4")
        _link_and_run_bootstrap_ir(stage4_sub_ir, work_dir / "stage4-binary-sub", 7, work_dir)
        stage4_mul_source = work_dir / "stage4-binary-mul.ez"
        stage4_mul_ir = work_dir / "stage4-binary-mul.ll"
        stage4_mul_source.write_text("const main = (): I32 => { return 4 * 6; };\n", encoding="utf-8")
        stage4_mul_compiled = subprocess.run([str(stage3_compiler), str(stage4_mul_source), str(stage4_mul_ir)], text=True, capture_output=True)
        if stage4_mul_compiled.stdout:
            print(stage4_mul_compiled.stdout, end="")
        if stage4_mul_compiled.stderr:
            print(stage4_mul_compiled.stderr, end="", file=sys.stderr)
        if stage4_mul_compiled.returncode != 0:
            raise CliError(f"stage3 编译 binary-mul 失败: {stage4_mul_compiled.returncode}")
        stage4_mul_text = stage4_mul_ir.read_text(encoding="utf-8")
        if "mul i32 4, 6" not in stage4_mul_text:
            raise CliError("stage3 输出 binary-mul 缺少 mul i32 4, 6")
        _link_and_run_bootstrap_ir(stage4_mul_ir, work_dir / "stage4-binary-mul", 24, work_dir)
        stage4_div_source = work_dir / "stage4-binary-div.ez"
        stage4_div_ir = work_dir / "stage4-binary-div.ll"
        stage4_div_source.write_text("const main = (): I32 => { return 8 / 2; };\n", encoding="utf-8")
        stage4_div_compiled = subprocess.run([str(stage3_compiler), str(stage4_div_source), str(stage4_div_ir)], text=True, capture_output=True)
        if stage4_div_compiled.stdout:
            print(stage4_div_compiled.stdout, end="")
        if stage4_div_compiled.stderr:
            print(stage4_div_compiled.stderr, end="", file=sys.stderr)
        if stage4_div_compiled.returncode != 0:
            raise CliError(f"stage3 编译 binary-div 失败: {stage4_div_compiled.returncode}")
        stage4_div_text = stage4_div_ir.read_text(encoding="utf-8")
        if "sdiv i32 8, 2" not in stage4_div_text:
            raise CliError("stage3 输出 binary-div 缺少 sdiv i32 8, 2")
        _link_and_run_bootstrap_ir(stage4_div_ir, work_dir / "stage4-binary-div", 4, work_dir)
        stage4_local_source = work_dir / "stage4-local-const.ez"
        stage4_local_ir = work_dir / "stage4-local-const.ll"
        stage4_local_source.write_text("const main = (): I32 => { const value = 7; return value; };\n", encoding="utf-8")
        stage4_local_compiled = subprocess.run([str(stage3_compiler), str(stage4_local_source), str(stage4_local_ir)], text=True, capture_output=True)
        if stage4_local_compiled.stdout:
            print(stage4_local_compiled.stdout, end="")
        if stage4_local_compiled.stderr:
            print(stage4_local_compiled.stderr, end="", file=sys.stderr)
        if stage4_local_compiled.returncode != 0:
            raise CliError(f"stage3 编译 local-const 失败: {stage4_local_compiled.returncode}")
        stage4_local_text = stage4_local_ir.read_text(encoding="utf-8")
        if "ret i32 7" not in stage4_local_text:
            raise CliError("stage3 输出 local-const 缺少 ret i32 7")
        _link_and_run_bootstrap_ir(stage4_local_ir, work_dir / "stage4-local-const", 7, work_dir)
        stage4_local_let_source = work_dir / "stage4-local-let.ez"
        stage4_local_let_ir = work_dir / "stage4-local-let.ll"
        stage4_local_let_source.write_text("const main = (): I32 => { let count: I32 = 12; return count; };\n", encoding="utf-8")
        stage4_local_let_compiled = subprocess.run([str(stage3_compiler), str(stage4_local_let_source), str(stage4_local_let_ir)], text=True, capture_output=True)
        if stage4_local_let_compiled.stdout:
            print(stage4_local_let_compiled.stdout, end="")
        if stage4_local_let_compiled.stderr:
            print(stage4_local_let_compiled.stderr, end="", file=sys.stderr)
        if stage4_local_let_compiled.returncode != 0:
            raise CliError(f"stage3 编译 local-let 失败: {stage4_local_let_compiled.returncode}")
        stage4_local_let_text = stage4_local_let_ir.read_text(encoding="utf-8")
        if "ret i32 12" not in stage4_local_let_text:
            raise CliError("stage3 输出 local-let 缺少 ret i32 12")
        _link_and_run_bootstrap_ir(stage4_local_let_ir, work_dir / "stage4-local-let", 12, work_dir)
        stage4_local_binary_source = work_dir / "stage4-local-binary.ez"
        stage4_local_binary_ir = work_dir / "stage4-local-binary.ll"
        stage4_local_binary_source.write_text("const main = (): I32 => { const value = 5 + 6; return value; };\n", encoding="utf-8")
        stage4_local_binary_compiled = subprocess.run([str(stage3_compiler), str(stage4_local_binary_source), str(stage4_local_binary_ir)], text=True, capture_output=True)
        if stage4_local_binary_compiled.stdout:
            print(stage4_local_binary_compiled.stdout, end="")
        if stage4_local_binary_compiled.stderr:
            print(stage4_local_binary_compiled.stderr, end="", file=sys.stderr)
        if stage4_local_binary_compiled.returncode != 0:
            raise CliError(f"stage3 编译 local-binary 失败: {stage4_local_binary_compiled.returncode}")
        stage4_local_binary_text = stage4_local_binary_ir.read_text(encoding="utf-8")
        if "add i32 5, 6" not in stage4_local_binary_text or "ret i32 %tmp" not in stage4_local_binary_text:
            raise CliError("stage3 输出 local-binary 缺少 add/ret IR")
        _link_and_run_bootstrap_ir(stage4_local_binary_ir, work_dir / "stage4-local-binary", 11, work_dir)
        stage4_local_int_return_samples = [
            ("local-ints-sub", "const main = (): I32 => { const left = 9; const right = 2; return left - right; };\n", "sub i32 9, 2", 7),
            ("local-ints-mul", "const main = (): I32 => { const left = 3; const right = 4; return left * right; };\n", "mul i32 3, 4", 12),
            ("local-ints-div", "const main = (): I32 => { const left = 8; const right = 2; return left / right; };\n", "sdiv i32 8, 2", 4),
            ("local-ints-ternary", "const main = (): I32 => { const left = 5; const right = 3; return left >= right ? 7 : 1; };\n", "icmp sge i32 5, 3", 7),
            ("local-ints-ternary-eq", "const main = (): I32 => { const left = 5; const right = 5; return left == right ? 8 : 1; };\n", "icmp eq i32 5, 5", 8),
            ("local-ints-ternary-ne", "const main = (): I32 => { const left = 5; const right = 3; return left != right ? 9 : 1; };\n", "icmp ne i32 5, 3", 9),
            ("local-ints-ternary-lt", "const main = (): I32 => { const left = 2; const right = 3; return left < right ? 10 : 1; };\n", "icmp slt i32 2, 3", 10),
            ("local-ints-ternary-le", "const main = (): I32 => { const left = 3; const right = 3; return left <= right ? 11 : 1; };\n", "icmp sle i32 3, 3", 11),
            ("local-ints-ternary-gt", "const main = (): I32 => { const left = 4; const right = 3; return left > right ? 12 : 1; };\n", "icmp sgt i32 4, 3", 12),
            ("local-logical-ternary", "const main = (): I32 => { const firstCode = 70; return (firstCode >= 65 && firstCode <= 90) ? tokenTypeIdentifier : tokenIdentifier; };\n", "and i1 %leftCond, %rightCond", 2),
            ("member-ternary", "struct CompileResult { ok: Bool; }; const main = (): I32 => { const compiled = CompileResult(ok = true); return compiled.ok ? 0 : 1; };\n", "select i1 %cond, i32 0, i32 1", 0),
            ("member-return", "struct ReadResult { token: I32; }; const main = (): I32 => { const result = ReadResult(token = 7); return result.token; };\n", "ret i32 7", 7),
            ("bool-member-return", "struct Result { ok: Bool; }; const main = (): Bool => { const result = Result(ok = true); return result.ok; };\n", "ret i32 1", 1),
            ("bool-member-guard-return", "struct Symbol { kind: I32; }; const main = (): Bool => { const symbol = Symbol(kind = 2); (symbol.kind == symbolMissing) ? { return false; }; return true; };\n", "icmp eq i32 2, 0", 1),
            ("guard-call-return", "struct Symbol { kind: I32; }; const emptySymbol = (): I32 => { return 0; }; const main = (): I32 => { const symbol = Symbol(kind = 2); (symbol.kind != symbolConst) ? { return emptySymbol(); }; return symbol; };\n", "icmp ne i32 2, 2", 2),
            ("negated-member-guard-return", "struct Result { ok: Bool; }; const emptySymbol = (): I32 => { return 0; }; const makeSymbolMembers = (): I32 => { return 2; }; const main = (): I32 => { const result = Result(ok = true); (!result.ok) ? { return emptySymbol(); }; return makeSymbolMembers(); };\n", "icmp eq i32 1, 0", 2),
            ("nested-member-guard-return", _bootstrap_nested_member_guard_return_source(), "icmp eq i32 3, 3", 2),
            ("nested-member-multi-branch-guard-return", _bootstrap_nested_member_multi_branch_guard_return_source(), "or i1 %leftCond, %rightCond", 2),
            ("nested-member-full-branch-guard-return", _bootstrap_nested_member_full_branch_guard_return_source(), "or i1 %cond0123, %cond45", 2),
            ("dict-guard-return", _bootstrap_dict_guard_return_source(), "icmp ne i32 2, 0", 2),
            ("generic-member-call-bool-return", _bootstrap_generic_member_call_bool_return_source(), "icmp ne i32 1, 0", 1),
            ("generic-param-member-call-bool-return", _bootstrap_generic_member_call_bool_return_source_for("paramNames", False), "icmp ne i32 0, 0", 0),
            ("generic-local-member-call-bool-return", _bootstrap_generic_member_call_bool_return_source_for("localNames", True), "icmp ne i32 1, 0", 1),
            ("bool-literal-return", "const main = (): Bool => { return true; };\n", "ret i32 1", 1),
            ("local-bool-return", "const main = (): Bool => { const ok = true; return ok; };\n", "ret i32 1", 1),
            ("local-bool-reassign", "const main = (): Bool => { let ok = false; ok = true; return ok; };\n", "ret i32 1", 1),
            ("local-bool-alias-assignment", "const main = (): Bool => { let ok = false; const alias = true; ok = alias; return ok; };\n", "ret i32 1", 1),
            ("local-bool-alias-assignment-false", "const main = (): Bool => { let ok = true; const alias = false; ok = alias; return ok; };\n", "ret i32 0", 0),
            ("local-token-kind", "const main = (): I32 => { const first = makeToken(kind = tokenEof, text = \"\", span = span); const second = makeToken(kind = tokenIdentifier, text = \"x\", span = span); return second.kind == tokenIdentifier ? 0 : 1; };\n", "icmp eq i32 1, 1", 0),
            ("local-node-name", "const main = (): I32 => { const ignored = makeAstNode(kind = astModule, name = \"ignored\", span = span); const node = makeAstNode(kind = astModule, name = \"target\", span = span); return strEqual(a = node.name, b = \"target\") ? 0 : 1; };\n", "c\"target\\00\"", 0),
            ("string-ternary", "const main = (): I32 => { return strEqual(a = \"blue\", b = \"blue\") ? 0 : 1; };\n", "@.str.left = private unnamed_addr constant [5 x i8]", 0),
            ("local-string", "const main = (): I32 => { const color = \"blue\"; return strEqual(a = color, b = \"blue\") ? 0 : 1; };\n", "@.str.left = private unnamed_addr constant [5 x i8]", 0),
            ("local-strings", "const main = (): I32 => { const left = \"blue\"; const right = \"blue\"; return strEqual(a = left, b = right) ? 0 : 1; };\n", "@.str.right = private unnamed_addr constant [5 x i8]", 0),
            ("string-escape", "const main = (): I32 => { return strEqual(a = \"a\\\"b\", b = \"a\\\"b\") ? 0 : 1; };\n", "c\"a\\22b\\00\"", 0),
            ("string-newline", "const main = (): I32 => { return strEqual(a = \"a\\nb\", b = \"a\\nb\") ? 0 : 1; };\n", "c\"a\\0Ab\\00\"", 0),
        ]
        stage4_local_int_return_paths = []
        for local_return_name, local_return_source_text, local_return_needle, local_return_exit_code in stage4_local_int_return_samples:
            local_return_source = work_dir / f"stage4-{local_return_name}.ez"
            local_return_ir = work_dir / f"stage4-{local_return_name}.ll"
            local_return_source.write_text(local_return_source_text, encoding="utf-8")
            local_return_compiled = subprocess.run([str(stage3_compiler), str(local_return_source), str(local_return_ir)], text=True, capture_output=True)
            if local_return_compiled.stdout:
                print(local_return_compiled.stdout, end="")
            if local_return_compiled.stderr:
                print(local_return_compiled.stderr, end="", file=sys.stderr)
            if local_return_compiled.returncode != 0:
                raise CliError(f"stage3 编译 {local_return_name} 失败: {local_return_compiled.returncode}")
            local_return_text = local_return_ir.read_text(encoding="utf-8")
            if local_return_needle not in local_return_text or "ret i32 " not in local_return_text:
                raise CliError(f"stage3 输出 {local_return_name} 缺少表达式/ret IR")
            _link_and_run_bootstrap_ir(local_return_ir, work_dir / f"stage4-{local_return_name}", local_return_exit_code, work_dir)
            stage4_local_int_return_paths.append((local_return_name, local_return_source, local_return_ir))
        stage4_local_int_expression_samples = [
            ("local-expression-binary", "const main = (): I32 => { const first = 1 + 2; const second = 8 + 9; return first + 4; };\n", "add i32 %value, 4", 7),
            ("local-right-expression-binary", "const main = (): I32 => { const first = 1 + 2; const second = 8 + 9; return 4 + first; };\n", "add i32 4, %value", 7),
            ("local-expression-ternary", "const main = (): I32 => { const first = 1 + 2; const second = 8 + 9; return first >= 3 ? 0 : 1; };\n", "icmp sge i32 %value, 3", 0),
            ("local-right-expression-ternary", "const main = (): I32 => { const first = 1 + 2; const second = 8 + 9; return 4 >= first ? 0 : 1; };\n", "icmp sge i32 4, %value", 0),
            ("local-int-expression-sub-copy", "const main = (): I32 => { const base = 9; const result = base - 2; return result; };\n", "sub i32 9, 2", 7),
            ("local-int-expression-mul-copy", "const main = (): I32 => { const base = 3; const result = base * 4; return result; };\n", "mul i32 3, 4", 12),
            ("local-int-expression-div-copy", "const main = (): I32 => { const base = 8; const result = base / 2; return result; };\n", "sdiv i32 8, 2", 4),
            ("local-two-int-expression-copy", "const main = (): I32 => { const left = 3; const right = 4; const result = left + right; return result; };\n", "add i32 3, 4", 7),
            ("local-two-int-expression-sub-copy", "const main = (): I32 => { const left = 9; const right = 2; const result = left - right; return result; };\n", "sub i32 9, 2", 7),
            ("local-two-int-expression-mul-copy", "const main = (): I32 => { const left = 3; const right = 4; const result = left * right; return result; };\n", "mul i32 3, 4", 12),
            ("local-two-int-expression-div-copy", "const main = (): I32 => { const left = 8; const right = 2; const result = left / right; return result; };\n", "sdiv i32 8, 2", 4),
        ]
        stage4_local_int_expression_paths = []
        for local_expression_name, local_expression_source_text, local_expression_needle, local_expression_exit_code in stage4_local_int_expression_samples:
            local_expression_source = work_dir / f"stage4-{local_expression_name}.ez"
            local_expression_ir = work_dir / f"stage4-{local_expression_name}.ll"
            local_expression_source.write_text(local_expression_source_text, encoding="utf-8")
            local_expression_compiled = subprocess.run([str(stage3_compiler), str(local_expression_source), str(local_expression_ir)], text=True, capture_output=True)
            if local_expression_compiled.stdout:
                print(local_expression_compiled.stdout, end="")
            if local_expression_compiled.stderr:
                print(local_expression_compiled.stderr, end="", file=sys.stderr)
            if local_expression_compiled.returncode != 0:
                raise CliError(f"stage3 编译 {local_expression_name} 失败: {local_expression_compiled.returncode}")
            local_expression_text = local_expression_ir.read_text(encoding="utf-8")
            if local_expression_needle not in local_expression_text or ("ret i32 %tmp" not in local_expression_text and "select i1 %cond" not in local_expression_text):
                raise CliError(f"stage3 输出 {local_expression_name} 缺少表达式/ret IR")
            _link_and_run_bootstrap_ir(local_expression_ir, work_dir / f"stage4-{local_expression_name}", local_expression_exit_code, work_dir)
            stage4_local_int_expression_paths.append((local_expression_name, local_expression_source, local_expression_ir))
        stage4_precedence_source = work_dir / "stage4-precedence.ez"
        stage4_precedence_ir = work_dir / "stage4-precedence.ll"
        stage4_precedence_source.write_text("const main = (): I32 => { return 1 + 2 * 3; };\n", encoding="utf-8")
        stage4_precedence_compiled = subprocess.run([str(stage3_compiler), str(stage4_precedence_source), str(stage4_precedence_ir)], text=True, capture_output=True)
        if stage4_precedence_compiled.stdout:
            print(stage4_precedence_compiled.stdout, end="")
        if stage4_precedence_compiled.stderr:
            print(stage4_precedence_compiled.stderr, end="", file=sys.stderr)
        if stage4_precedence_compiled.returncode != 0:
            raise CliError(f"stage3 编译 precedence 失败: {stage4_precedence_compiled.returncode}")
        stage4_precedence_text = stage4_precedence_ir.read_text(encoding="utf-8")
        if "mul i32 2, 3" not in stage4_precedence_text or "add i32 1, %rhs" not in stage4_precedence_text:
            raise CliError("stage3 输出 precedence 缺少 mul/add 优先级 IR")
        _link_and_run_bootstrap_ir(stage4_precedence_ir, work_dir / "stage4-precedence", 7, work_dir)
        stage4_precedence_sub_source = work_dir / "stage4-precedence-sub-div.ez"
        stage4_precedence_sub_ir = work_dir / "stage4-precedence-sub-div.ll"
        stage4_precedence_sub_source.write_text("const main = (): I32 => { return 10 - 6 / 2; };\n", encoding="utf-8")
        stage4_precedence_sub_compiled = subprocess.run([str(stage3_compiler), str(stage4_precedence_sub_source), str(stage4_precedence_sub_ir)], text=True, capture_output=True)
        if stage4_precedence_sub_compiled.stdout:
            print(stage4_precedence_sub_compiled.stdout, end="")
        if stage4_precedence_sub_compiled.stderr:
            print(stage4_precedence_sub_compiled.stderr, end="", file=sys.stderr)
        if stage4_precedence_sub_compiled.returncode != 0:
            raise CliError(f"stage3 编译 precedence-sub-div 失败: {stage4_precedence_sub_compiled.returncode}")
        stage4_precedence_sub_text = stage4_precedence_sub_ir.read_text(encoding="utf-8")
        if "sdiv i32 6, 2" not in stage4_precedence_sub_text or "sub i32 10, %rhs" not in stage4_precedence_sub_text:
            raise CliError("stage3 输出 precedence-sub-div 缺少 sdiv/sub 优先级 IR")
        _link_and_run_bootstrap_ir(stage4_precedence_sub_ir, work_dir / "stage4-precedence-sub-div", 7, work_dir)
        stage4_left_precedence_source = work_dir / "stage4-left-precedence.ez"
        stage4_left_precedence_ir = work_dir / "stage4-left-precedence.ll"
        stage4_left_precedence_source.write_text("const main = (): I32 => { return 2 * 3 + 1; };\n", encoding="utf-8")
        stage4_left_precedence_compiled = subprocess.run([str(stage3_compiler), str(stage4_left_precedence_source), str(stage4_left_precedence_ir)], text=True, capture_output=True)
        if stage4_left_precedence_compiled.stdout:
            print(stage4_left_precedence_compiled.stdout, end="")
        if stage4_left_precedence_compiled.stderr:
            print(stage4_left_precedence_compiled.stderr, end="", file=sys.stderr)
        if stage4_left_precedence_compiled.returncode != 0:
            raise CliError(f"stage3 编译 left-precedence 失败: {stage4_left_precedence_compiled.returncode}")
        stage4_left_precedence_text = stage4_left_precedence_ir.read_text(encoding="utf-8")
        if "mul i32 2, 3" not in stage4_left_precedence_text or "add i32 %lhs, 1" not in stage4_left_precedence_text:
            raise CliError("stage3 输出 left-precedence 缺少 mul/add 左结合优先级 IR")
        _link_and_run_bootstrap_ir(stage4_left_precedence_ir, work_dir / "stage4-left-precedence", 7, work_dir)
        stage4_left_group_source = work_dir / "stage4-left-group.ez"
        stage4_left_group_ir = work_dir / "stage4-left-group.ll"
        stage4_left_group_source.write_text("const main = (): I32 => { return (1 + 2) * 3; };\n", encoding="utf-8")
        stage4_left_group_compiled = subprocess.run([str(stage3_compiler), str(stage4_left_group_source), str(stage4_left_group_ir)], text=True, capture_output=True)
        if stage4_left_group_compiled.stdout:
            print(stage4_left_group_compiled.stdout, end="")
        if stage4_left_group_compiled.stderr:
            print(stage4_left_group_compiled.stderr, end="", file=sys.stderr)
        if stage4_left_group_compiled.returncode != 0:
            raise CliError(f"stage3 编译 left-group 失败: {stage4_left_group_compiled.returncode}")
        stage4_left_group_text = stage4_left_group_ir.read_text(encoding="utf-8")
        if "add i32 1, 2" not in stage4_left_group_text or "mul i32 %lhs, 3" not in stage4_left_group_text:
            raise CliError("stage3 输出 left-group 缺少 add/mul 分组 IR")
        _link_and_run_bootstrap_ir(stage4_left_group_ir, work_dir / "stage4-left-group", 9, work_dir)
        stage4_right_group_source = work_dir / "stage4-right-group.ez"
        stage4_right_group_ir = work_dir / "stage4-right-group.ll"
        stage4_right_group_source.write_text("const main = (): I32 => { return 1 * (2 + 3); };\n", encoding="utf-8")
        stage4_right_group_compiled = subprocess.run([str(stage3_compiler), str(stage4_right_group_source), str(stage4_right_group_ir)], text=True, capture_output=True)
        if stage4_right_group_compiled.stdout:
            print(stage4_right_group_compiled.stdout, end="")
        if stage4_right_group_compiled.stderr:
            print(stage4_right_group_compiled.stderr, end="", file=sys.stderr)
        if stage4_right_group_compiled.returncode != 0:
            raise CliError(f"stage3 编译 right-group 失败: {stage4_right_group_compiled.returncode}")
        stage4_right_group_text = stage4_right_group_ir.read_text(encoding="utf-8")
        if "add i32 2, 3" not in stage4_right_group_text or "mul i32 1, %rhs" not in stage4_right_group_text:
            raise CliError("stage3 输出 right-group 缺少 add/mul 分组 IR")
        _link_and_run_bootstrap_ir(stage4_right_group_ir, work_dir / "stage4-right-group", 5, work_dir)
        stage4_ternary_source = work_dir / "stage4-ternary-ge.ez"
        stage4_ternary_ir = work_dir / "stage4-ternary-ge.ll"
        stage4_ternary_source.write_text("const main = (): I32 => { return 2 >= 1 ? 5 : 9; };\n", encoding="utf-8")
        stage4_ternary_compiled = subprocess.run([str(stage3_compiler), str(stage4_ternary_source), str(stage4_ternary_ir)], text=True, capture_output=True)
        if stage4_ternary_compiled.stdout:
            print(stage4_ternary_compiled.stdout, end="")
        if stage4_ternary_compiled.stderr:
            print(stage4_ternary_compiled.stderr, end="", file=sys.stderr)
        if stage4_ternary_compiled.returncode != 0:
            raise CliError(f"stage3 编译 ternary-ge 失败: {stage4_ternary_compiled.returncode}")
        stage4_ternary_text = stage4_ternary_ir.read_text(encoding="utf-8")
        if "icmp sge i32 2, 1" not in stage4_ternary_text or "select i1 %cond, i32 5, i32 9" not in stage4_ternary_text:
            raise CliError("stage3 输出 ternary-ge 缺少 icmp/select IR")
        _link_and_run_bootstrap_ir(stage4_ternary_ir, work_dir / "stage4-ternary-ge", 5, work_dir)
        stage4_ternary_eq_source = work_dir / "stage4-ternary-eq.ez"
        stage4_ternary_eq_ir = work_dir / "stage4-ternary-eq.ll"
        stage4_ternary_eq_source.write_text("const main = (): I32 => { return 2 == 2 ? 6 : 9; };\n", encoding="utf-8")
        stage4_ternary_eq_compiled = subprocess.run([str(stage3_compiler), str(stage4_ternary_eq_source), str(stage4_ternary_eq_ir)], text=True, capture_output=True)
        if stage4_ternary_eq_compiled.stdout:
            print(stage4_ternary_eq_compiled.stdout, end="")
        if stage4_ternary_eq_compiled.stderr:
            print(stage4_ternary_eq_compiled.stderr, end="", file=sys.stderr)
        if stage4_ternary_eq_compiled.returncode != 0:
            raise CliError(f"stage3 编译 ternary-eq 失败: {stage4_ternary_eq_compiled.returncode}")
        stage4_ternary_eq_text = stage4_ternary_eq_ir.read_text(encoding="utf-8")
        if "icmp eq i32 2, 2" not in stage4_ternary_eq_text or "select i1 %cond, i32 6, i32 9" not in stage4_ternary_eq_text:
            raise CliError("stage3 输出 ternary-eq 缺少 icmp/select IR")
        _link_and_run_bootstrap_ir(stage4_ternary_eq_ir, work_dir / "stage4-ternary-eq", 6, work_dir)
        stage4_ternary_variants = [
            ("ne", "2 != 3", "icmp ne i32 2, 3", 7),
            ("lt", "1 < 2", "icmp slt i32 1, 2", 8),
            ("le", "2 <= 2", "icmp sle i32 2, 2", 9),
            ("gt", "3 > 2", "icmp sgt i32 3, 2", 10),
        ]
        for ternary_name, ternary_condition, ternary_needle, ternary_exit_code in stage4_ternary_variants:
            ternary_source = work_dir / f"stage4-ternary-{ternary_name}.ez"
            ternary_ir = work_dir / f"stage4-ternary-{ternary_name}.ll"
            ternary_source.write_text(f"const main = (): I32 => {{ return {ternary_condition} ? {ternary_exit_code} : 99; }};\n", encoding="utf-8")
            ternary_compiled = subprocess.run([str(stage3_compiler), str(ternary_source), str(ternary_ir)], text=True, capture_output=True)
            if ternary_compiled.stdout:
                print(ternary_compiled.stdout, end="")
            if ternary_compiled.stderr:
                print(ternary_compiled.stderr, end="", file=sys.stderr)
            if ternary_compiled.returncode != 0:
                raise CliError(f"stage3 编译 ternary-{ternary_name} 失败: {ternary_compiled.returncode}")
            ternary_text = ternary_ir.read_text(encoding="utf-8")
            if ternary_needle not in ternary_text or f"select i1 %cond, i32 {ternary_exit_code}, i32 99" not in ternary_text:
                raise CliError(f"stage3 输出 ternary-{ternary_name} 缺少 icmp/select IR")
            _link_and_run_bootstrap_ir(ternary_ir, work_dir / f"stage4-ternary-{ternary_name}", ternary_exit_code, work_dir)
        stage4_block_ternary_source = work_dir / "stage4-block-ternary.ez"
        stage4_block_ternary_ir = work_dir / "stage4-block-ternary.ll"
        stage4_block_ternary_source.write_text("const main = (): I32 => { (1 == 1) ? { return 5; }; return 9; };\n", encoding="utf-8")
        stage4_block_ternary_compiled = subprocess.run([str(stage3_compiler), str(stage4_block_ternary_source), str(stage4_block_ternary_ir)], text=True, capture_output=True)
        if stage4_block_ternary_compiled.stdout:
            print(stage4_block_ternary_compiled.stdout, end="")
        if stage4_block_ternary_compiled.stderr:
            print(stage4_block_ternary_compiled.stderr, end="", file=sys.stderr)
        if stage4_block_ternary_compiled.returncode != 0:
            raise CliError(f"stage3 编译 block-ternary 失败: {stage4_block_ternary_compiled.returncode}")
        stage4_block_ternary_text = stage4_block_ternary_ir.read_text(encoding="utf-8")
        if "icmp eq i32 1, 1" not in stage4_block_ternary_text or "select i1 %cond, i32 5, i32 9" not in stage4_block_ternary_text:
            raise CliError("stage3 输出 block-ternary 缺少 icmp/select IR")
        _link_and_run_bootstrap_ir(stage4_block_ternary_ir, work_dir / "stage4-block-ternary", 5, work_dir)
        stage4_call_source = work_dir / "stage4-call.ez"
        stage4_call_ir = work_dir / "stage4-call.ll"
        stage4_call_source.write_text("const meaning = (): I32 => { return 42; };\nconst main = (): I32 => { const value = meaning(); return value; };\n", encoding="utf-8")
        stage4_call_compiled = subprocess.run([str(stage3_compiler), str(stage4_call_source), str(stage4_call_ir)], text=True, capture_output=True)
        if stage4_call_compiled.stdout:
            print(stage4_call_compiled.stdout, end="")
        if stage4_call_compiled.stderr:
            print(stage4_call_compiled.stderr, end="", file=sys.stderr)
        if stage4_call_compiled.returncode != 0:
            raise CliError(f"stage3 编译 call 失败: {stage4_call_compiled.returncode}")
        stage4_call_text = stage4_call_ir.read_text(encoding="utf-8")
        if "define i32 @meaning()" not in stage4_call_text or "call i32 @meaning()" not in stage4_call_text:
            raise CliError("stage3 输出 call 缺少函数定义或调用 IR")
        _link_and_run_bootstrap_ir(stage4_call_ir, work_dir / "stage4-call", 42, work_dir)
        stage4_local_call_typed_let_source = work_dir / "stage4-local-call-typed-let.ez"
        stage4_local_call_typed_let_ir = work_dir / "stage4-local-call-typed-let.ll"
        stage4_local_call_typed_let_source.write_text(_bootstrap_local_call_typed_let_source(), encoding="utf-8")
        stage4_local_call_typed_let_compiled = subprocess.run([str(stage3_compiler), str(stage4_local_call_typed_let_source), str(stage4_local_call_typed_let_ir)], text=True, capture_output=True)
        if stage4_local_call_typed_let_compiled.stdout:
            print(stage4_local_call_typed_let_compiled.stdout, end="")
        if stage4_local_call_typed_let_compiled.stderr:
            print(stage4_local_call_typed_let_compiled.stderr, end="", file=sys.stderr)
        if stage4_local_call_typed_let_compiled.returncode != 0:
            raise CliError(f"stage3 编译 local-call-typed-let 失败: {stage4_local_call_typed_let_compiled.returncode}")
        stage4_local_call_typed_let_text = stage4_local_call_typed_let_ir.read_text(encoding="utf-8")
        if "define i32 @second()" not in stage4_local_call_typed_let_text or "call i32 @second()" not in stage4_local_call_typed_let_text:
            raise CliError("stage3 输出 local-call-typed-let 缺少 typed let 局部调用 IR")
        _link_and_run_bootstrap_ir(stage4_local_call_typed_let_ir, work_dir / "stage4-local-call-typed-let", 42, work_dir)
        stage4_local_call_typed_let_copy_source = work_dir / "stage4-local-call-typed-let-copy.ez"
        stage4_local_call_typed_let_copy_ir = work_dir / "stage4-local-call-typed-let-copy.ll"
        stage4_local_call_typed_let_copy_source.write_text(_bootstrap_local_call_typed_let_copy_source(), encoding="utf-8")
        stage4_local_call_typed_let_copy_compiled = subprocess.run([str(stage3_compiler), str(stage4_local_call_typed_let_copy_source), str(stage4_local_call_typed_let_copy_ir)], text=True, capture_output=True)
        if stage4_local_call_typed_let_copy_compiled.stdout:
            print(stage4_local_call_typed_let_copy_compiled.stdout, end="")
        if stage4_local_call_typed_let_copy_compiled.stderr:
            print(stage4_local_call_typed_let_copy_compiled.stderr, end="", file=sys.stderr)
        if stage4_local_call_typed_let_copy_compiled.returncode != 0:
            raise CliError(f"stage3 编译 local-call-typed-let-copy 失败: {stage4_local_call_typed_let_copy_compiled.returncode}")
        stage4_local_call_typed_let_copy_text = stage4_local_call_typed_let_copy_ir.read_text(encoding="utf-8")
        if "define i32 @second()" not in stage4_local_call_typed_let_copy_text or "call i32 @second()" not in stage4_local_call_typed_let_copy_text:
            raise CliError("stage3 输出 local-call-typed-let-copy 缺少 typed let copy 局部调用 IR")
        _link_and_run_bootstrap_ir(stage4_local_call_typed_let_copy_ir, work_dir / "stage4-local-call-typed-let-copy", 42, work_dir)
        stage4_local_call_typed_let_copy_binary_source = work_dir / "stage4-local-call-typed-let-copy-binary.ez"
        stage4_local_call_typed_let_copy_binary_ir = work_dir / "stage4-local-call-typed-let-copy-binary.ll"
        stage4_local_call_typed_let_copy_binary_source.write_text(_bootstrap_local_call_typed_let_copy_binary_source(), encoding="utf-8")
        stage4_local_call_typed_let_copy_binary_compiled = subprocess.run([str(stage3_compiler), str(stage4_local_call_typed_let_copy_binary_source), str(stage4_local_call_typed_let_copy_binary_ir)], text=True, capture_output=True)
        if stage4_local_call_typed_let_copy_binary_compiled.stdout:
            print(stage4_local_call_typed_let_copy_binary_compiled.stdout, end="")
        if stage4_local_call_typed_let_copy_binary_compiled.stderr:
            print(stage4_local_call_typed_let_copy_binary_compiled.stderr, end="", file=sys.stderr)
        if stage4_local_call_typed_let_copy_binary_compiled.returncode != 0:
            raise CliError(f"stage3 编译 local-call-typed-let-copy-binary 失败: {stage4_local_call_typed_let_copy_binary_compiled.returncode}")
        stage4_local_call_typed_let_copy_binary_text = stage4_local_call_typed_let_copy_binary_ir.read_text(encoding="utf-8")
        if "call i32 @second()" not in stage4_local_call_typed_let_copy_binary_text or "add i32 %call, 2" not in stage4_local_call_typed_let_copy_binary_text:
            raise CliError("stage3 输出 local-call-typed-let-copy-binary 缺少 typed let copy binary 局部调用 IR")
        _link_and_run_bootstrap_ir(stage4_local_call_typed_let_copy_binary_ir, work_dir / "stage4-local-call-typed-let-copy-binary", 42, work_dir)
        stage4_local_call_typed_let_copy_ternary_source = work_dir / "stage4-local-call-typed-let-copy-ternary.ez"
        stage4_local_call_typed_let_copy_ternary_ir = work_dir / "stage4-local-call-typed-let-copy-ternary.ll"
        stage4_local_call_typed_let_copy_ternary_source.write_text(_bootstrap_local_call_typed_let_copy_ternary_source(), encoding="utf-8")
        stage4_local_call_typed_let_copy_ternary_compiled = subprocess.run([str(stage3_compiler), str(stage4_local_call_typed_let_copy_ternary_source), str(stage4_local_call_typed_let_copy_ternary_ir)], text=True, capture_output=True)
        if stage4_local_call_typed_let_copy_ternary_compiled.stdout:
            print(stage4_local_call_typed_let_copy_ternary_compiled.stdout, end="")
        if stage4_local_call_typed_let_copy_ternary_compiled.stderr:
            print(stage4_local_call_typed_let_copy_ternary_compiled.stderr, end="", file=sys.stderr)
        if stage4_local_call_typed_let_copy_ternary_compiled.returncode != 0:
            raise CliError(f"stage3 编译 local-call-typed-let-copy-ternary 失败: {stage4_local_call_typed_let_copy_ternary_compiled.returncode}")
        stage4_local_call_typed_let_copy_ternary_text = stage4_local_call_typed_let_copy_ternary_ir.read_text(encoding="utf-8")
        if "call i32 @second()" not in stage4_local_call_typed_let_copy_ternary_text or "icmp sge i32 %call, 40" not in stage4_local_call_typed_let_copy_ternary_text or "select i1 %cond, i32 7, i32 3" not in stage4_local_call_typed_let_copy_ternary_text:
            raise CliError("stage3 输出 local-call-typed-let-copy-ternary 缺少 typed let copy ternary 局部调用 IR")
        _link_and_run_bootstrap_ir(stage4_local_call_typed_let_copy_ternary_ir, work_dir / "stage4-local-call-typed-let-copy-ternary", 7, work_dir)
        stage4_local_call_typed_let_copy_ternary_variants = [
            ("eq", "==", 40, 11, "icmp eq i32 %call, 40"),
            ("ne", "!=", 41, 12, "icmp ne i32 %call, 41"),
            ("lt", "<", 41, 13, "icmp slt i32 %call, 41"),
            ("le", "<=", 40, 14, "icmp sle i32 %call, 40"),
            ("gt", ">", 39, 15, "icmp sgt i32 %call, 39"),
        ]
        for ternary_name, ternary_operator, ternary_right, ternary_then, ternary_needle in stage4_local_call_typed_let_copy_ternary_variants:
            ternary_source = work_dir / f"stage4-local-call-typed-let-copy-ternary-{ternary_name}.ez"
            ternary_ir = work_dir / f"stage4-local-call-typed-let-copy-ternary-{ternary_name}.ll"
            ternary_source.write_text(_bootstrap_local_call_typed_let_copy_ternary_variant_source(ternary_operator, ternary_right, ternary_then), encoding="utf-8")
            ternary_compiled = subprocess.run([str(stage3_compiler), str(ternary_source), str(ternary_ir)], text=True, capture_output=True)
            if ternary_compiled.stdout:
                print(ternary_compiled.stdout, end="")
            if ternary_compiled.stderr:
                print(ternary_compiled.stderr, end="", file=sys.stderr)
            if ternary_compiled.returncode != 0:
                raise CliError(f"stage3 编译 local-call-typed-let-copy-ternary-{ternary_name} 失败: {ternary_compiled.returncode}")
            ternary_text = ternary_ir.read_text(encoding="utf-8")
            if "call i32 @second()" not in ternary_text or ternary_needle not in ternary_text or f"select i1 %cond, i32 {ternary_then}, i32 3" not in ternary_text:
                raise CliError(f"stage3 输出 local-call-typed-let-copy-ternary-{ternary_name} 缺少 typed let copy ternary 变体局部调用 IR")
            _link_and_run_bootstrap_ir(ternary_ir, work_dir / f"stage4-local-call-typed-let-copy-ternary-{ternary_name}", ternary_then, work_dir)
        stage4_call_logical_source = work_dir / "stage4-call-logical.ez"
        stage4_call_logical_ir = work_dir / "stage4-call-logical.ll"
        stage4_call_logical_source.write_text("const isAlpha = (): I32 => { return 1; };\nconst isDigit = (): I32 => { return 0; };\nconst main = (): I32 => { return isAlpha() || isDigit(); };\n", encoding="utf-8")
        stage4_call_logical_compiled = subprocess.run([str(stage3_compiler), str(stage4_call_logical_source), str(stage4_call_logical_ir)], text=True, capture_output=True)
        if stage4_call_logical_compiled.stdout:
            print(stage4_call_logical_compiled.stdout, end="")
        if stage4_call_logical_compiled.stderr:
            print(stage4_call_logical_compiled.stderr, end="", file=sys.stderr)
        if stage4_call_logical_compiled.returncode != 0:
            raise CliError(f"stage3 编译 call-logical 失败: {stage4_call_logical_compiled.returncode}")
        stage4_call_logical_text = stage4_call_logical_ir.read_text(encoding="utf-8")
        if "define i32 @isAlpha()" not in stage4_call_logical_text or "define i32 @isDigit()" not in stage4_call_logical_text or "call i32 @isAlpha()" not in stage4_call_logical_text or "call i32 @isDigit()" not in stage4_call_logical_text or "or i1 %leftCond, %rightCond" not in stage4_call_logical_text or "zext i1 %cond to i32" not in stage4_call_logical_text:
            raise CliError("stage3 输出 call-logical 缺少函数定义或逻辑调用 IR")
        _link_and_run_bootstrap_ir(stage4_call_logical_ir, work_dir / "stage4-call-logical", 1, work_dir)
        stage4_call_member_compare_source = work_dir / "stage4-call-member-compare.ez"
        stage4_call_member_compare_ir = work_dir / "stage4-call-member-compare.ll"
        stage4_call_member_compare_source.write_text("const readKind = (value: I32): I32 => { return 2; }; const main = (): Bool => { return readKind(value = 1).kind != symbolMissing; };\n", encoding="utf-8")
        stage4_call_member_compare_compiled = subprocess.run([str(stage3_compiler), str(stage4_call_member_compare_source), str(stage4_call_member_compare_ir)], text=True, capture_output=True)
        if stage4_call_member_compare_compiled.stdout:
            print(stage4_call_member_compare_compiled.stdout, end="")
        if stage4_call_member_compare_compiled.stderr:
            print(stage4_call_member_compare_compiled.stderr, end="", file=sys.stderr)
        if stage4_call_member_compare_compiled.returncode != 0:
            raise CliError(f"stage3 编译 call-member-compare 失败: {stage4_call_member_compare_compiled.returncode}")
        stage4_call_member_compare_text = stage4_call_member_compare_ir.read_text(encoding="utf-8")
        if "define i32 @readKind(i32 %value)" not in stage4_call_member_compare_text or "call i32 @readKind(i32 1)" not in stage4_call_member_compare_text or "icmp ne i32 %call, 0" not in stage4_call_member_compare_text or "zext i1 %cond to i32" not in stage4_call_member_compare_text:
            raise CliError("stage3 输出 call-member-compare 缺少函数定义或成员比较调用 IR")
        _link_and_run_bootstrap_ir(stage4_call_member_compare_ir, work_dir / "stage4-call-member-compare", 1, work_dir)
        stage4_two_param_call_member_compare_source = work_dir / "stage4-two-param-call-member-compare.ez"
        stage4_two_param_call_member_compare_ir = work_dir / "stage4-two-param-call-member-compare.ll"
        stage4_two_param_call_member_compare_source.write_text(_bootstrap_two_param_call_member_compare_source(), encoding="utf-8")
        stage4_two_param_call_member_compare_compiled = subprocess.run([str(stage3_compiler), str(stage4_two_param_call_member_compare_source), str(stage4_two_param_call_member_compare_ir)], text=True, capture_output=True)
        if stage4_two_param_call_member_compare_compiled.stdout:
            print(stage4_two_param_call_member_compare_compiled.stdout, end="")
        if stage4_two_param_call_member_compare_compiled.stderr:
            print(stage4_two_param_call_member_compare_compiled.stderr, end="", file=sys.stderr)
        if stage4_two_param_call_member_compare_compiled.returncode != 0:
            raise CliError(f"stage3 编译 two-param-call-member-compare 失败: {stage4_two_param_call_member_compare_compiled.returncode}")
        stage4_two_param_call_member_compare_text = stage4_two_param_call_member_compare_ir.read_text(encoding="utf-8")
        if "define i32 @requireSymbol(i32 %result, i8* %name)" not in stage4_two_param_call_member_compare_text or "define i32 @hasSymbol(i32 %result, i8* %name)" not in stage4_two_param_call_member_compare_text or "call i32 @requireSymbol(i32 %result, i8* %name)" not in stage4_two_param_call_member_compare_text or "zext i1 %cond to i32" not in stage4_two_param_call_member_compare_text:
            raise CliError("stage3 输出 two-param-call-member-compare 缺少双参数成员比较调用 IR")
        stage4_two_param_direct_call_source = work_dir / "stage4-two-param-direct-call.ez"
        stage4_two_param_direct_call_ir = work_dir / "stage4-two-param-direct-call.ll"
        stage4_two_param_direct_call_source.write_text(_bootstrap_two_param_direct_call_source(), encoding="utf-8")
        stage4_two_param_direct_call_compiled = subprocess.run([str(stage3_compiler), str(stage4_two_param_direct_call_source), str(stage4_two_param_direct_call_ir)], text=True, capture_output=True)
        if stage4_two_param_direct_call_compiled.stdout:
            print(stage4_two_param_direct_call_compiled.stdout, end="")
        if stage4_two_param_direct_call_compiled.stderr:
            print(stage4_two_param_direct_call_compiled.stderr, end="", file=sys.stderr)
        if stage4_two_param_direct_call_compiled.returncode != 0:
            raise CliError(f"stage3 编译 two-param-direct-call 失败: {stage4_two_param_direct_call_compiled.returncode}")
        stage4_two_param_direct_call_text = stage4_two_param_direct_call_ir.read_text(encoding="utf-8")
        if "@.str.arg.name = private unnamed_addr constant [5 x i8]" not in stage4_two_param_direct_call_text or 'c"main\\00"' not in stage4_two_param_direct_call_text or "define i32 @requireSymbol(i32 %result, i8* %name)" not in stage4_two_param_direct_call_text or "call i32 @requireSymbol(i32 2, i8* %nameArg)" not in stage4_two_param_direct_call_text or "ret i32 %tmp" not in stage4_two_param_direct_call_text:
            raise CliError("stage3 输出 two-param-direct-call 缺少双参数直接调用 IR")
        _link_and_run_bootstrap_ir(stage4_two_param_direct_call_ir, work_dir / "stage4-two-param-direct-call", 2, work_dir)
        stage4_three_param_direct_call_source = work_dir / "stage4-three-param-direct-call.ez"
        stage4_three_param_direct_call_ir = work_dir / "stage4-three-param-direct-call.ll"
        stage4_three_param_direct_call_source.write_text(_bootstrap_three_param_direct_call_source(), encoding="utf-8")
        stage4_three_param_direct_call_compiled = subprocess.run([str(stage3_compiler), str(stage4_three_param_direct_call_source), str(stage4_three_param_direct_call_ir)], text=True, capture_output=True)
        if stage4_three_param_direct_call_compiled.stdout:
            print(stage4_three_param_direct_call_compiled.stdout, end="")
        if stage4_three_param_direct_call_compiled.stderr:
            print(stage4_three_param_direct_call_compiled.stderr, end="", file=sys.stderr)
        if stage4_three_param_direct_call_compiled.returncode != 0:
            raise CliError(f"stage3 编译 three-param-direct-call 失败: {stage4_three_param_direct_call_compiled.returncode}")
        stage4_three_param_direct_call_text = stage4_three_param_direct_call_ir.read_text(encoding="utf-8")
        for needle in _bootstrap_three_param_direct_call_needles():
            if needle not in stage4_three_param_direct_call_text:
                raise CliError(f"stage3 输出 three-param-direct-call 缺少 {needle}")
        _link_and_run_bootstrap_ir(stage4_three_param_direct_call_ir, work_dir / "stage4-three-param-direct-call", 1, work_dir)
        stage4_three_param_success_direct_call_source = work_dir / "stage4-three-param-success-direct-call.ez"
        stage4_three_param_success_direct_call_ir = work_dir / "stage4-three-param-success-direct-call.ll"
        stage4_three_param_success_direct_call_source.write_text(_bootstrap_three_param_success_direct_call_source(), encoding="utf-8")
        stage4_three_param_success_direct_call_compiled = subprocess.run([str(stage3_compiler), str(stage4_three_param_success_direct_call_source), str(stage4_three_param_success_direct_call_ir)], text=True, capture_output=True)
        if stage4_three_param_success_direct_call_compiled.stdout:
            print(stage4_three_param_success_direct_call_compiled.stdout, end="")
        if stage4_three_param_success_direct_call_compiled.stderr:
            print(stage4_three_param_success_direct_call_compiled.stderr, end="", file=sys.stderr)
        if stage4_three_param_success_direct_call_compiled.returncode != 0:
            raise CliError(f"stage3 编译 three-param-success-direct-call 失败: {stage4_three_param_success_direct_call_compiled.returncode}")
        stage4_three_param_success_direct_call_text = stage4_three_param_success_direct_call_ir.read_text(encoding="utf-8")
        for needle in _bootstrap_three_param_success_direct_call_needles():
            if needle not in stage4_three_param_success_direct_call_text:
                raise CliError(f"stage3 输出 three-param-success-direct-call 缺少 {needle}")
        _link_and_run_bootstrap_ir(stage4_three_param_success_direct_call_ir, work_dir / "stage4-three-param-success-direct-call", 0, work_dir)
        stage4_three_param_member_str_direct_call_source = work_dir / "stage4-three-param-member-str-direct-call.ez"
        stage4_three_param_member_str_direct_call_ir = work_dir / "stage4-three-param-member-str-direct-call.ll"
        stage4_three_param_member_str_direct_call_source.write_text(_bootstrap_three_param_member_str_direct_call_source(), encoding="utf-8")
        stage4_three_param_member_str_direct_call_compiled = subprocess.run([str(stage3_compiler), str(stage4_three_param_member_str_direct_call_source), str(stage4_three_param_member_str_direct_call_ir)], text=True, capture_output=True)
        if stage4_three_param_member_str_direct_call_compiled.stdout:
            print(stage4_three_param_member_str_direct_call_compiled.stdout, end="")
        if stage4_three_param_member_str_direct_call_compiled.stderr:
            print(stage4_three_param_member_str_direct_call_compiled.stderr, end="", file=sys.stderr)
        if stage4_three_param_member_str_direct_call_compiled.returncode != 0:
            raise CliError(f"stage3 编译 three-param-member-str-direct-call 失败: {stage4_three_param_member_str_direct_call_compiled.returncode}")
        stage4_three_param_member_str_direct_call_text = stage4_three_param_member_str_direct_call_ir.read_text(encoding="utf-8")
        for needle in _bootstrap_three_param_member_str_direct_call_needles():
            if needle not in stage4_three_param_member_str_direct_call_text:
                raise CliError(f"stage3 输出 three-param-member-str-direct-call 缺少 {needle}")
        _link_and_run_bootstrap_ir(stage4_three_param_member_str_direct_call_ir, work_dir / "stage4-three-param-member-str-direct-call", 0, work_dir)
        stage4_two_str_param_forwarded_direct_call_source = work_dir / "stage4-two-str-param-forwarded-direct-call.ez"
        stage4_two_str_param_forwarded_direct_call_ir = work_dir / "stage4-two-str-param-forwarded-direct-call.ll"
        stage4_two_str_param_forwarded_direct_call_source.write_text(_bootstrap_main_two_str_param_forwarded_direct_call_source(), encoding="utf-8")
        stage4_two_str_param_forwarded_direct_call_compiled = subprocess.run([str(stage3_compiler), str(stage4_two_str_param_forwarded_direct_call_source), str(stage4_two_str_param_forwarded_direct_call_ir)], text=True, capture_output=True)
        if stage4_two_str_param_forwarded_direct_call_compiled.stdout:
            print(stage4_two_str_param_forwarded_direct_call_compiled.stdout, end="")
        if stage4_two_str_param_forwarded_direct_call_compiled.stderr:
            print(stage4_two_str_param_forwarded_direct_call_compiled.stderr, end="", file=sys.stderr)
        if stage4_two_str_param_forwarded_direct_call_compiled.returncode != 0:
            raise CliError(f"stage3 编译 two-str-param-forwarded-direct-call 失败: {stage4_two_str_param_forwarded_direct_call_compiled.returncode}")
        stage4_two_str_param_forwarded_direct_call_text = stage4_two_str_param_forwarded_direct_call_ir.read_text(encoding="utf-8")
        for needle in _bootstrap_main_two_str_param_forwarded_direct_call_needles():
            if needle not in stage4_two_str_param_forwarded_direct_call_text:
                raise CliError(f"stage3 输出 two-str-param-forwarded-direct-call 缺少 {needle}")
        _link_and_run_bootstrap_ir(stage4_two_str_param_forwarded_direct_call_ir, work_dir / "stage4-two-str-param-forwarded-direct-call", 7, work_dir)
        stage4_two_str_param_forwarded_emit_result_call_source = work_dir / "stage4-two-str-param-forwarded-emit-result-call.ez"
        stage4_two_str_param_forwarded_emit_result_call_ir = work_dir / "stage4-two-str-param-forwarded-emit-result-call.ll"
        stage4_two_str_param_forwarded_emit_result_call_source.write_text(_bootstrap_main_two_str_param_forwarded_emit_result_call_source(), encoding="utf-8")
        stage4_two_str_param_forwarded_emit_result_call_compiled = subprocess.run([str(stage3_compiler), str(stage4_two_str_param_forwarded_emit_result_call_source), str(stage4_two_str_param_forwarded_emit_result_call_ir)], text=True, capture_output=True)
        if stage4_two_str_param_forwarded_emit_result_call_compiled.stdout:
            print(stage4_two_str_param_forwarded_emit_result_call_compiled.stdout, end="")
        if stage4_two_str_param_forwarded_emit_result_call_compiled.stderr:
            print(stage4_two_str_param_forwarded_emit_result_call_compiled.stderr, end="", file=sys.stderr)
        if stage4_two_str_param_forwarded_emit_result_call_compiled.returncode != 0:
            raise CliError(f"stage3 编译 two-str-param-forwarded-emit-result-call 失败: {stage4_two_str_param_forwarded_emit_result_call_compiled.returncode}")
        stage4_two_str_param_forwarded_emit_result_call_text = stage4_two_str_param_forwarded_emit_result_call_ir.read_text(encoding="utf-8")
        for needle in _bootstrap_main_two_str_param_forwarded_emit_result_call_needles():
            if needle not in stage4_two_str_param_forwarded_emit_result_call_text:
                raise CliError(f"stage3 输出 two-str-param-forwarded-emit-result-call 缺少 {needle}")
        _link_and_run_bootstrap_ir(stage4_two_str_param_forwarded_emit_result_call_ir, work_dir / "stage4-two-str-param-forwarded-emit-result-call", 0, work_dir)
        stage4_two_str_param_forwarded_emit_result_call_failure_source = work_dir / "stage4-two-str-param-forwarded-emit-result-call-failure.ez"
        stage4_two_str_param_forwarded_emit_result_call_failure_ir = work_dir / "stage4-two-str-param-forwarded-emit-result-call-failure.ll"
        stage4_two_str_param_forwarded_emit_result_call_failure_source.write_text(_bootstrap_main_two_str_param_forwarded_emit_result_call_failure_source(), encoding="utf-8")
        stage4_two_str_param_forwarded_emit_result_call_failure_compiled = subprocess.run([str(stage3_compiler), str(stage4_two_str_param_forwarded_emit_result_call_failure_source), str(stage4_two_str_param_forwarded_emit_result_call_failure_ir)], text=True, capture_output=True)
        if stage4_two_str_param_forwarded_emit_result_call_failure_compiled.stdout:
            print(stage4_two_str_param_forwarded_emit_result_call_failure_compiled.stdout, end="")
        if stage4_two_str_param_forwarded_emit_result_call_failure_compiled.stderr:
            print(stage4_two_str_param_forwarded_emit_result_call_failure_compiled.stderr, end="", file=sys.stderr)
        if stage4_two_str_param_forwarded_emit_result_call_failure_compiled.returncode != 0:
            raise CliError(f"stage3 编译 two-str-param-forwarded-emit-result-call-failure 失败: {stage4_two_str_param_forwarded_emit_result_call_failure_compiled.returncode}")
        stage4_two_str_param_forwarded_emit_result_call_failure_text = stage4_two_str_param_forwarded_emit_result_call_failure_ir.read_text(encoding="utf-8")
        for needle in _bootstrap_main_two_str_param_forwarded_emit_result_call_failure_needles():
            if needle not in stage4_two_str_param_forwarded_emit_result_call_failure_text:
                raise CliError(f"stage3 输出 two-str-param-forwarded-emit-result-call-failure 缺少 {needle}")
        _link_and_run_bootstrap_ir(stage4_two_str_param_forwarded_emit_result_call_failure_ir, work_dir / "stage4-two-str-param-forwarded-emit-result-call-failure", 1, work_dir)
        stage4_many_calls_source = work_dir / "stage4-local-many-calls.ez"
        stage4_many_calls_ir = work_dir / "stage4-local-many-calls.ll"
        stage4_many_calls_source.write_text(_bootstrap_many_local_calls_source(), encoding="utf-8")
        stage4_many_calls_compiled = subprocess.run([str(stage3_compiler), str(stage4_many_calls_source), str(stage4_many_calls_ir)], text=True, capture_output=True)
        if stage4_many_calls_compiled.stdout:
            print(stage4_many_calls_compiled.stdout, end="")
        if stage4_many_calls_compiled.stderr:
            print(stage4_many_calls_compiled.stderr, end="", file=sys.stderr)
        if stage4_many_calls_compiled.returncode != 0:
            raise CliError(f"stage3 编译 local-many-calls 失败: {stage4_many_calls_compiled.returncode}")
        stage4_many_calls_text = stage4_many_calls_ir.read_text(encoding="utf-8")
        if "define i32 @finalCall()" not in stage4_many_calls_text or "call i32 @finalCall()" not in stage4_many_calls_text:
            raise CliError("stage3 输出 local-many-calls 缺少大量局部调用 IR")
        _link_and_run_bootstrap_ir(stage4_many_calls_ir, work_dir / "stage4-local-many-calls", 42, work_dir)
        stage4_many_let_calls_source = work_dir / "stage4-local-many-let-calls.ez"
        stage4_many_let_calls_ir = work_dir / "stage4-local-many-let-calls.ll"
        stage4_many_let_calls_source.write_text(_bootstrap_many_local_calls_source(local_keyword="let"), encoding="utf-8")
        stage4_many_let_calls_compiled = subprocess.run([str(stage3_compiler), str(stage4_many_let_calls_source), str(stage4_many_let_calls_ir)], text=True, capture_output=True)
        if stage4_many_let_calls_compiled.stdout:
            print(stage4_many_let_calls_compiled.stdout, end="")
        if stage4_many_let_calls_compiled.stderr:
            print(stage4_many_let_calls_compiled.stderr, end="", file=sys.stderr)
        if stage4_many_let_calls_compiled.returncode != 0:
            raise CliError(f"stage3 编译 local-many-let-calls 失败: {stage4_many_let_calls_compiled.returncode}")
        stage4_many_let_calls_text = stage4_many_let_calls_ir.read_text(encoding="utf-8")
        if "define i32 @finalCall()" not in stage4_many_let_calls_text or "call i32 @finalCall()" not in stage4_many_let_calls_text:
            raise CliError("stage3 输出 local-many-let-calls 缺少大量 let 局部调用 IR")
        _link_and_run_bootstrap_ir(stage4_many_let_calls_ir, work_dir / "stage4-local-many-let-calls", 42, work_dir)
        stage4_many_ints_source = work_dir / "stage4-local-many-ints.ez"
        stage4_many_ints_ir = work_dir / "stage4-local-many-ints.ll"
        stage4_many_ints_source.write_text(_bootstrap_many_local_ints_source(), encoding="utf-8")
        stage4_many_ints_compiled = subprocess.run([str(stage3_compiler), str(stage4_many_ints_source), str(stage4_many_ints_ir)], text=True, capture_output=True)
        if stage4_many_ints_compiled.stdout:
            print(stage4_many_ints_compiled.stdout, end="")
        if stage4_many_ints_compiled.stderr:
            print(stage4_many_ints_compiled.stderr, end="", file=sys.stderr)
        if stage4_many_ints_compiled.returncode != 0:
            raise CliError(f"stage3 编译 local-many-ints 失败: {stage4_many_ints_compiled.returncode}")
        stage4_many_ints_text = stage4_many_ints_ir.read_text(encoding="utf-8")
        if "ret i32 40" not in stage4_many_ints_text:
            raise CliError("stage3 输出 local-many-ints 缺少最后一个局部整数返回 IR")
        _link_and_run_bootstrap_ir(stage4_many_ints_ir, work_dir / "stage4-local-many-ints", 40, work_dir)
        stage4_call_binary_source = work_dir / "stage4-call-binary.ez"
        stage4_call_binary_ir = work_dir / "stage4-call-binary.ll"
        stage4_call_binary_source.write_text("const meaning = (): I32 => { return 40; };\nconst main = (): I32 => { const value = meaning(); return value + 2; };\n", encoding="utf-8")
        stage4_call_binary_compiled = subprocess.run([str(stage3_compiler), str(stage4_call_binary_source), str(stage4_call_binary_ir)], text=True, capture_output=True)
        if stage4_call_binary_compiled.stdout:
            print(stage4_call_binary_compiled.stdout, end="")
        if stage4_call_binary_compiled.stderr:
            print(stage4_call_binary_compiled.stderr, end="", file=sys.stderr)
        if stage4_call_binary_compiled.returncode != 0:
            raise CliError(f"stage3 编译 call-binary 失败: {stage4_call_binary_compiled.returncode}")
        stage4_call_binary_text = stage4_call_binary_ir.read_text(encoding="utf-8")
        if "call i32 @meaning()" not in stage4_call_binary_text or "add i32 %call, 2" not in stage4_call_binary_text:
            raise CliError("stage3 输出 call-binary 缺少调用后加法 IR")
        _link_and_run_bootstrap_ir(stage4_call_binary_ir, work_dir / "stage4-call-binary", 42, work_dir)
        stage4_call_ternary_source = work_dir / "stage4-call-ternary.ez"
        stage4_call_ternary_ir = work_dir / "stage4-call-ternary.ll"
        stage4_call_ternary_source.write_text("const meaning = (): I32 => { return 40; };\nconst main = (): I32 => { const value = meaning(); return value >= 40 ? 7 : 3; };\n", encoding="utf-8")
        stage4_call_ternary_compiled = subprocess.run([str(stage3_compiler), str(stage4_call_ternary_source), str(stage4_call_ternary_ir)], text=True, capture_output=True)
        if stage4_call_ternary_compiled.stdout:
            print(stage4_call_ternary_compiled.stdout, end="")
        if stage4_call_ternary_compiled.stderr:
            print(stage4_call_ternary_compiled.stderr, end="", file=sys.stderr)
        if stage4_call_ternary_compiled.returncode != 0:
            raise CliError(f"stage3 编译 call-ternary 失败: {stage4_call_ternary_compiled.returncode}")
        stage4_call_ternary_text = stage4_call_ternary_ir.read_text(encoding="utf-8")
        if "call i32 @meaning()" not in stage4_call_ternary_text or "icmp sge i32 %call, 40" not in stage4_call_ternary_text or "select i1 %cond, i32 7, i32 3" not in stage4_call_ternary_text:
            raise CliError("stage3 输出 call-ternary 缺少调用后三元 IR")
        _link_and_run_bootstrap_ir(stage4_call_ternary_ir, work_dir / "stage4-call-ternary", 7, work_dir)
        stage4_call_ternary_eq_source = work_dir / "stage4-call-ternary-eq.ez"
        stage4_call_ternary_eq_ir = work_dir / "stage4-call-ternary-eq.ll"
        stage4_call_ternary_eq_source.write_text("const meaning = (): I32 => { return 42; };\nconst main = (): I32 => { const value = meaning(); return value == 42 ? 11 : 3; };\n", encoding="utf-8")
        stage4_call_ternary_eq_compiled = subprocess.run([str(stage3_compiler), str(stage4_call_ternary_eq_source), str(stage4_call_ternary_eq_ir)], text=True, capture_output=True)
        if stage4_call_ternary_eq_compiled.stdout:
            print(stage4_call_ternary_eq_compiled.stdout, end="")
        if stage4_call_ternary_eq_compiled.stderr:
            print(stage4_call_ternary_eq_compiled.stderr, end="", file=sys.stderr)
        if stage4_call_ternary_eq_compiled.returncode != 0:
            raise CliError(f"stage3 编译 call-ternary-eq 失败: {stage4_call_ternary_eq_compiled.returncode}")
        stage4_call_ternary_eq_text = stage4_call_ternary_eq_ir.read_text(encoding="utf-8")
        if "call i32 @meaning()" not in stage4_call_ternary_eq_text or "icmp eq i32 %call, 42" not in stage4_call_ternary_eq_text or "select i1 %cond, i32 11, i32 3" not in stage4_call_ternary_eq_text:
            raise CliError("stage3 输出 call-ternary-eq 缺少 call/icmp/select IR")
        _link_and_run_bootstrap_ir(stage4_call_ternary_eq_ir, work_dir / "stage4-call-ternary-eq", 11, work_dir)
        stage4_call_ternary_variants = [
            ("ne", "const meaning = (): I32 => { return 41; };\nconst main = (): I32 => { const value = meaning(); return value != 42 ? 12 : 3; };\n", "icmp ne i32 %call, 42", 12),
            ("lt", "const meaning = (): I32 => { return 39; };\nconst main = (): I32 => { const value = meaning(); return value < 40 ? 13 : 3; };\n", "icmp slt i32 %call, 40", 13),
            ("le", "const meaning = (): I32 => { return 40; };\nconst main = (): I32 => { const value = meaning(); return value <= 40 ? 14 : 3; };\n", "icmp sle i32 %call, 40", 14),
            ("gt", "const meaning = (): I32 => { return 41; };\nconst main = (): I32 => { const value = meaning(); return value > 40 ? 15 : 3; };\n", "icmp sgt i32 %call, 40", 15),
        ]
        stage4_call_ternary_variant_paths = []
        for call_ternary_name, call_ternary_source_text, call_ternary_needle, call_ternary_exit_code in stage4_call_ternary_variants:
            call_ternary_source = work_dir / f"stage4-call-ternary-{call_ternary_name}.ez"
            call_ternary_ir = work_dir / f"stage4-call-ternary-{call_ternary_name}.ll"
            call_ternary_source.write_text(call_ternary_source_text, encoding="utf-8")
            call_ternary_compiled = subprocess.run([str(stage3_compiler), str(call_ternary_source), str(call_ternary_ir)], text=True, capture_output=True)
            if call_ternary_compiled.stdout:
                print(call_ternary_compiled.stdout, end="")
            if call_ternary_compiled.stderr:
                print(call_ternary_compiled.stderr, end="", file=sys.stderr)
            if call_ternary_compiled.returncode != 0:
                raise CliError(f"stage3 编译 call-ternary-{call_ternary_name} 失败: {call_ternary_compiled.returncode}")
            call_ternary_text = call_ternary_ir.read_text(encoding="utf-8")
            if "call i32 @meaning()" not in call_ternary_text or call_ternary_needle not in call_ternary_text or f"select i1 %cond, i32 {call_ternary_exit_code}, i32 3" not in call_ternary_text:
                raise CliError(f"stage3 输出 call-ternary-{call_ternary_name} 缺少 call/icmp/select IR")
            _link_and_run_bootstrap_ir(call_ternary_ir, work_dir / f"stage4-call-ternary-{call_ternary_name}", call_ternary_exit_code, work_dir)
            stage4_call_ternary_variant_paths.append((f"call-ternary-{call_ternary_name}", call_ternary_source, call_ternary_ir))
        verify_stage4_repeat("return-seven", stage4_source, stage4_ir)
        verify_stage4_repeat("binary-add", stage4_add_source, stage4_add_ir)
        verify_stage4_repeat("binary-sub", stage4_sub_source, stage4_sub_ir)
        verify_stage4_repeat("binary-mul", stage4_mul_source, stage4_mul_ir)
        verify_stage4_repeat("binary-div", stage4_div_source, stage4_div_ir)
        verify_stage4_repeat("local-const", stage4_local_source, stage4_local_ir)
        verify_stage4_repeat("local-let", stage4_local_let_source, stage4_local_let_ir)
        verify_stage4_repeat("local-binary", stage4_local_binary_source, stage4_local_binary_ir)
        for local_return_name, local_return_source, local_return_ir in stage4_local_int_return_paths:
            verify_stage4_repeat(local_return_name, local_return_source, local_return_ir)
        for local_expression_name, local_expression_source, local_expression_ir in stage4_local_int_expression_paths:
            verify_stage4_repeat(local_expression_name, local_expression_source, local_expression_ir)
        verify_stage4_repeat("precedence", stage4_precedence_source, stage4_precedence_ir)
        verify_stage4_repeat("precedence-sub-div", stage4_precedence_sub_source, stage4_precedence_sub_ir)
        verify_stage4_repeat("left-precedence", stage4_left_precedence_source, stage4_left_precedence_ir)
        verify_stage4_repeat("left-group", stage4_left_group_source, stage4_left_group_ir)
        verify_stage4_repeat("right-group", stage4_right_group_source, stage4_right_group_ir)
        verify_stage4_repeat("ternary-ge", stage4_ternary_source, stage4_ternary_ir)
        verify_stage4_repeat("ternary-eq", stage4_ternary_eq_source, stage4_ternary_eq_ir)
        for ternary_name, _ternary_condition, _ternary_needle, _ternary_exit_code in stage4_ternary_variants:
            verify_stage4_repeat(f"ternary-{ternary_name}", work_dir / f"stage4-ternary-{ternary_name}.ez", work_dir / f"stage4-ternary-{ternary_name}.ll")
        verify_stage4_repeat("block-ternary", stage4_block_ternary_source, stage4_block_ternary_ir)
        verify_stage4_repeat("call", stage4_call_source, stage4_call_ir)
        verify_stage4_repeat("call-logical", stage4_call_logical_source, stage4_call_logical_ir)
        verify_stage4_repeat("call-member-compare", stage4_call_member_compare_source, stage4_call_member_compare_ir)
        verify_stage4_repeat("two-param-call-member-compare", stage4_two_param_call_member_compare_source, stage4_two_param_call_member_compare_ir)
        verify_stage4_repeat("two-param-direct-call", stage4_two_param_direct_call_source, stage4_two_param_direct_call_ir)
        verify_stage4_repeat("three-param-direct-call", stage4_three_param_direct_call_source, stage4_three_param_direct_call_ir)
        verify_stage4_repeat("three-param-success-direct-call", stage4_three_param_success_direct_call_source, stage4_three_param_success_direct_call_ir)
        verify_stage4_repeat("three-param-member-str-direct-call", stage4_three_param_member_str_direct_call_source, stage4_three_param_member_str_direct_call_ir)
        verify_stage4_repeat("two-str-param-forwarded-direct-call", stage4_two_str_param_forwarded_direct_call_source, stage4_two_str_param_forwarded_direct_call_ir)
        verify_stage4_repeat("two-str-param-forwarded-emit-result-call", stage4_two_str_param_forwarded_emit_result_call_source, stage4_two_str_param_forwarded_emit_result_call_ir)
        verify_stage4_repeat("two-str-param-forwarded-emit-result-call-failure", stage4_two_str_param_forwarded_emit_result_call_failure_source, stage4_two_str_param_forwarded_emit_result_call_failure_ir)
        verify_stage4_repeat("call-binary", stage4_call_binary_source, stage4_call_binary_ir)
        verify_stage4_repeat("call-ternary", stage4_call_ternary_source, stage4_call_ternary_ir)
        verify_stage4_repeat("call-ternary-eq", stage4_call_ternary_eq_source, stage4_call_ternary_eq_ir)
        for call_ternary_name, call_ternary_source, call_ternary_ir in stage4_call_ternary_variant_paths:
            verify_stage4_repeat(call_ternary_name, call_ternary_source, call_ternary_ir)
        stage3_seven_source = work_dir / "stage3-return-seven.ez"
        stage3_seven_ir = work_dir / "stage3-return-seven.ll"
        stage3_seven_source.write_text("const main = (): I32 => { return 7; };\n", encoding="utf-8")
        compile_stage2_sample("return-seven", stage3_seven_source, stage3_seven_ir, ["ret i32 7"])
        _link_and_run_bootstrap_ir(stage3_seven_ir, work_dir / "stage3-return-seven", 7, work_dir)
        stage3_local_source = work_dir / "stage3-local-const.ez"
        stage3_local_ir = work_dir / "stage3-local-const.ll"
        stage3_local_source.write_text("const main = (): I32 => { const value = 7; return value; };\n", encoding="utf-8")
        compile_stage2_sample("local-const", stage3_local_source, stage3_local_ir, ["ret i32 7"])
        _link_and_run_bootstrap_ir(stage3_local_ir, work_dir / "stage3-local-const", 7, work_dir)
        stage3_local_let_source = work_dir / "stage3-local-let.ez"
        stage3_local_let_ir = work_dir / "stage3-local-let.ll"
        stage3_local_let_source.write_text("const main = (): I32 => { let count: I32 = 12; return count; };\n", encoding="utf-8")
        compile_stage2_sample("local-let", stage3_local_let_source, stage3_local_let_ir, ["ret i32 12"])
        _link_and_run_bootstrap_ir(stage3_local_let_ir, work_dir / "stage3-local-let", 12, work_dir)
        stage3_local_binary_source = work_dir / "stage3-local-binary.ez"
        stage3_local_binary_ir = work_dir / "stage3-local-binary.ll"
        stage3_local_binary_source.write_text("const main = (): I32 => { const value = 5 + 6; return value; };\n", encoding="utf-8")
        compile_stage2_sample("local-binary", stage3_local_binary_source, stage3_local_binary_ir, ["add i32 5, 6", "ret i32 %tmp"])
        _link_and_run_bootstrap_ir(stage3_local_binary_ir, work_dir / "stage3-local-binary", 11, work_dir)
        stage3_local_int_return_samples = [
            ("local-ints-sub", "const main = (): I32 => { const left = 9; const right = 2; return left - right; };\n", "sub i32 9, 2", 7),
            ("local-ints-mul", "const main = (): I32 => { const left = 3; const right = 4; return left * right; };\n", "mul i32 3, 4", 12),
            ("local-ints-div", "const main = (): I32 => { const left = 8; const right = 2; return left / right; };\n", "sdiv i32 8, 2", 4),
            ("local-ints-ternary", "const main = (): I32 => { const left = 5; const right = 3; return left >= right ? 7 : 1; };\n", "icmp sge i32 5, 3", 7),
            ("local-ints-ternary-eq", "const main = (): I32 => { const left = 5; const right = 5; return left == right ? 8 : 1; };\n", "icmp eq i32 5, 5", 8),
            ("local-ints-ternary-ne", "const main = (): I32 => { const left = 5; const right = 3; return left != right ? 9 : 1; };\n", "icmp ne i32 5, 3", 9),
            ("local-ints-ternary-lt", "const main = (): I32 => { const left = 2; const right = 3; return left < right ? 10 : 1; };\n", "icmp slt i32 2, 3", 10),
            ("local-ints-ternary-le", "const main = (): I32 => { const left = 3; const right = 3; return left <= right ? 11 : 1; };\n", "icmp sle i32 3, 3", 11),
            ("local-ints-ternary-gt", "const main = (): I32 => { const left = 4; const right = 3; return left > right ? 12 : 1; };\n", "icmp sgt i32 4, 3", 12),
            ("local-logical-ternary", "const main = (): I32 => { const firstCode = 70; return (firstCode >= 65 && firstCode <= 90) ? tokenTypeIdentifier : tokenIdentifier; };\n", "and i1 %leftCond, %rightCond", 2),
            ("member-ternary", "struct CompileResult { ok: Bool; }; const main = (): I32 => { const compiled = CompileResult(ok = true); return compiled.ok ? 0 : 1; };\n", "select i1 %cond, i32 0, i32 1", 0),
            ("member-return", "struct ReadResult { token: I32; }; const main = (): I32 => { const result = ReadResult(token = 7); return result.token; };\n", "ret i32 7", 7),
            ("bool-member-return", "struct Result { ok: Bool; }; const main = (): Bool => { const result = Result(ok = true); return result.ok; };\n", "ret i32 1", 1),
            ("bool-member-guard-return", "struct Symbol { kind: I32; }; const main = (): Bool => { const symbol = Symbol(kind = 2); (symbol.kind == symbolMissing) ? { return false; }; return true; };\n", "icmp eq i32 2, 0", 1),
            ("guard-call-return", "struct Symbol { kind: I32; }; const emptySymbol = (): I32 => { return 0; }; const main = (): I32 => { const symbol = Symbol(kind = 2); (symbol.kind != symbolConst) ? { return emptySymbol(); }; return symbol; };\n", "icmp ne i32 2, 2", 2),
            ("negated-member-guard-return", "struct Result { ok: Bool; }; const emptySymbol = (): I32 => { return 0; }; const makeSymbolMembers = (): I32 => { return 2; }; const main = (): I32 => { const result = Result(ok = true); (!result.ok) ? { return emptySymbol(); }; return makeSymbolMembers(); };\n", "icmp eq i32 1, 0", 2),
            ("nested-member-guard-return", _bootstrap_nested_member_guard_return_source(), "icmp eq i32 3, 3", 2),
            ("nested-member-multi-branch-guard-return", _bootstrap_nested_member_multi_branch_guard_return_source(), "or i1 %leftCond, %rightCond", 2),
            ("nested-member-full-branch-guard-return", _bootstrap_nested_member_full_branch_guard_return_source(), "or i1 %cond0123, %cond45", 2),
            ("dict-guard-return", _bootstrap_dict_guard_return_source(), "icmp ne i32 2, 0", 2),
            ("generic-member-call-bool-return", _bootstrap_generic_member_call_bool_return_source(), "icmp ne i32 1, 0", 1),
            ("generic-param-member-call-bool-return", _bootstrap_generic_member_call_bool_return_source_for("paramNames", False), "icmp ne i32 0, 0", 0),
            ("generic-local-member-call-bool-return", _bootstrap_generic_member_call_bool_return_source_for("localNames", True), "icmp ne i32 1, 0", 1),
            ("bool-literal-return", "const main = (): Bool => { return true; };\n", "ret i32 1", 1),
            ("local-bool-return", "const main = (): Bool => { const ok = true; return ok; };\n", "ret i32 1", 1),
            ("local-bool-reassign", "const main = (): Bool => { let ok = false; ok = true; return ok; };\n", "ret i32 1", 1),
            ("local-bool-alias-assignment", "const main = (): Bool => { let ok = false; const alias = true; ok = alias; return ok; };\n", "ret i32 1", 1),
            ("local-bool-alias-assignment-false", "const main = (): Bool => { let ok = true; const alias = false; ok = alias; return ok; };\n", "ret i32 0", 0),
            ("local-token-kind", "const main = (): I32 => { const first = makeToken(kind = tokenEof, text = \"\", span = span); const second = makeToken(kind = tokenIdentifier, text = \"x\", span = span); return second.kind == tokenIdentifier ? 0 : 1; };\n", "icmp eq i32 1, 1", 0),
            ("local-node-name", "const main = (): I32 => { const ignored = makeAstNode(kind = astModule, name = \"ignored\", span = span); const node = makeAstNode(kind = astModule, name = \"target\", span = span); return strEqual(a = node.name, b = \"target\") ? 0 : 1; };\n", "c\"target\\00\"", 0),
            ("string-ternary", "const main = (): I32 => { return strEqual(a = \"blue\", b = \"blue\") ? 0 : 1; };\n", "@.str.left = private unnamed_addr constant [5 x i8]", 0),
            ("local-string", "const main = (): I32 => { const color = \"blue\"; return strEqual(a = color, b = \"blue\") ? 0 : 1; };\n", "@.str.left = private unnamed_addr constant [5 x i8]", 0),
            ("local-strings", "const main = (): I32 => { const left = \"blue\"; const right = \"blue\"; return strEqual(a = left, b = right) ? 0 : 1; };\n", "@.str.right = private unnamed_addr constant [5 x i8]", 0),
            ("string-escape", "const main = (): I32 => { return strEqual(a = \"a\\\"b\", b = \"a\\\"b\") ? 0 : 1; };\n", "c\"a\\22b\\00\"", 0),
            ("string-newline", "const main = (): I32 => { return strEqual(a = \"a\\nb\", b = \"a\\nb\") ? 0 : 1; };\n", "c\"a\\0Ab\\00\"", 0),
        ]
        for local_return_name, local_return_source_text, local_return_needle, local_return_exit_code in stage3_local_int_return_samples:
            local_return_source = work_dir / f"stage3-{local_return_name}.ez"
            local_return_ir = work_dir / f"stage3-{local_return_name}.ll"
            local_return_source.write_text(local_return_source_text, encoding="utf-8")
            compile_stage2_sample(local_return_name, local_return_source, local_return_ir, [local_return_needle])
            _link_and_run_bootstrap_ir(local_return_ir, work_dir / f"stage3-{local_return_name}", local_return_exit_code, work_dir)
        stage3_local_int_expression_samples = [
            ("local-expression-binary", "const main = (): I32 => { const first = 1 + 2; const second = 8 + 9; return first + 4; };\n", "add i32 %value, 4", 7),
            ("local-right-expression-binary", "const main = (): I32 => { const first = 1 + 2; const second = 8 + 9; return 4 + first; };\n", "add i32 4, %value", 7),
            ("local-expression-ternary", "const main = (): I32 => { const first = 1 + 2; const second = 8 + 9; return first >= 3 ? 0 : 1; };\n", "icmp sge i32 %value, 3", 0),
            ("local-right-expression-ternary", "const main = (): I32 => { const first = 1 + 2; const second = 8 + 9; return 4 >= first ? 0 : 1; };\n", "icmp sge i32 4, %value", 0),
            ("local-int-expression-sub-copy", "const main = (): I32 => { const base = 9; const result = base - 2; return result; };\n", "sub i32 9, 2", 7),
            ("local-int-expression-mul-copy", "const main = (): I32 => { const base = 3; const result = base * 4; return result; };\n", "mul i32 3, 4", 12),
            ("local-int-expression-div-copy", "const main = (): I32 => { const base = 8; const result = base / 2; return result; };\n", "sdiv i32 8, 2", 4),
            ("local-two-int-expression-copy", "const main = (): I32 => { const left = 3; const right = 4; const result = left + right; return result; };\n", "add i32 3, 4", 7),
            ("local-two-int-expression-sub-copy", "const main = (): I32 => { const left = 9; const right = 2; const result = left - right; return result; };\n", "sub i32 9, 2", 7),
            ("local-two-int-expression-mul-copy", "const main = (): I32 => { const left = 3; const right = 4; const result = left * right; return result; };\n", "mul i32 3, 4", 12),
            ("local-two-int-expression-div-copy", "const main = (): I32 => { const left = 8; const right = 2; const result = left / right; return result; };\n", "sdiv i32 8, 2", 4),
        ]
        for local_expression_name, local_expression_source_text, local_expression_needle, local_expression_exit_code in stage3_local_int_expression_samples:
            local_expression_source = work_dir / f"stage3-{local_expression_name}.ez"
            local_expression_ir = work_dir / f"stage3-{local_expression_name}.ll"
            local_expression_source.write_text(local_expression_source_text, encoding="utf-8")
            compile_stage2_sample(local_expression_name, local_expression_source, local_expression_ir, [local_expression_needle])
            _link_and_run_bootstrap_ir(local_expression_ir, work_dir / f"stage3-{local_expression_name}", local_expression_exit_code, work_dir)
        stage3_add_source = work_dir / "stage3-binary-add.ez"
        stage3_add_ir = work_dir / "stage3-binary-add.ll"
        stage3_add_source.write_text("const main = (): I32 => { return 1 + 2; };\n", encoding="utf-8")
        compile_stage2_sample("binary-add", stage3_add_source, stage3_add_ir, ["add i32 1, 2", "ret i32 %tmp"])
        _link_and_run_bootstrap_ir(stage3_add_ir, work_dir / "stage3-binary-add", 3, work_dir)
        stage3_sub_source = work_dir / "stage3-binary-sub.ez"
        stage3_sub_ir = work_dir / "stage3-binary-sub.ll"
        stage3_sub_source.write_text("const main = (): I32 => { return 11 - 4; };\n", encoding="utf-8")
        compile_stage2_sample("binary-sub", stage3_sub_source, stage3_sub_ir, ["sub i32 11, 4", "ret i32 %tmp"])
        _link_and_run_bootstrap_ir(stage3_sub_ir, work_dir / "stage3-binary-sub", 7, work_dir)
        stage3_mul_source = work_dir / "stage3-binary-mul.ez"
        stage3_mul_ir = work_dir / "stage3-binary-mul.ll"
        stage3_mul_source.write_text("const main = (): I32 => { return 4 * 6; };\n", encoding="utf-8")
        compile_stage2_sample("binary-mul", stage3_mul_source, stage3_mul_ir, ["mul i32 4, 6", "ret i32 %tmp"])
        _link_and_run_bootstrap_ir(stage3_mul_ir, work_dir / "stage3-binary-mul", 24, work_dir)
        stage3_div_source = work_dir / "stage3-binary-div.ez"
        stage3_div_ir = work_dir / "stage3-binary-div.ll"
        stage3_div_source.write_text("const main = (): I32 => { return 8 / 2; };\n", encoding="utf-8")
        compile_stage2_sample("binary-div", stage3_div_source, stage3_div_ir, ["sdiv i32 8, 2", "ret i32 %tmp"])
        _link_and_run_bootstrap_ir(stage3_div_ir, work_dir / "stage3-binary-div", 4, work_dir)
        stage3_precedence_source = work_dir / "stage3-precedence.ez"
        stage3_precedence_ir = work_dir / "stage3-precedence.ll"
        stage3_precedence_source.write_text("const main = (): I32 => { return 1 + 2 * 3; };\n", encoding="utf-8")
        compile_stage2_sample("precedence", stage3_precedence_source, stage3_precedence_ir, ["mul i32 2, 3", "add i32 1, %rhs"])
        _link_and_run_bootstrap_ir(stage3_precedence_ir, work_dir / "stage3-precedence", 7, work_dir)
        stage3_precedence_sub_source = work_dir / "stage3-precedence-sub-div.ez"
        stage3_precedence_sub_ir = work_dir / "stage3-precedence-sub-div.ll"
        stage3_precedence_sub_source.write_text("const main = (): I32 => { return 10 - 6 / 2; };\n", encoding="utf-8")
        compile_stage2_sample("precedence-sub-div", stage3_precedence_sub_source, stage3_precedence_sub_ir, ["sdiv i32 6, 2", "sub i32 10, %rhs"])
        _link_and_run_bootstrap_ir(stage3_precedence_sub_ir, work_dir / "stage3-precedence-sub-div", 7, work_dir)
        stage3_left_precedence_source = work_dir / "stage3-left-precedence.ez"
        stage3_left_precedence_ir = work_dir / "stage3-left-precedence.ll"
        stage3_left_precedence_source.write_text("const main = (): I32 => { return 2 * 3 + 1; };\n", encoding="utf-8")
        compile_stage2_sample("left-precedence", stage3_left_precedence_source, stage3_left_precedence_ir, ["mul i32 2, 3", "add i32 %lhs, 1"])
        _link_and_run_bootstrap_ir(stage3_left_precedence_ir, work_dir / "stage3-left-precedence", 7, work_dir)
        stage3_left_group_source = work_dir / "stage3-left-group.ez"
        stage3_left_group_ir = work_dir / "stage3-left-group.ll"
        stage3_left_group_source.write_text("const main = (): I32 => { return (1 + 2) * 3; };\n", encoding="utf-8")
        compile_stage2_sample("left-group", stage3_left_group_source, stage3_left_group_ir, ["add i32 1, 2", "mul i32 %lhs, 3"])
        _link_and_run_bootstrap_ir(stage3_left_group_ir, work_dir / "stage3-left-group", 9, work_dir)
        stage3_right_group_source = work_dir / "stage3-right-group.ez"
        stage3_right_group_ir = work_dir / "stage3-right-group.ll"
        stage3_right_group_source.write_text("const main = (): I32 => { return 1 * (2 + 3); };\n", encoding="utf-8")
        compile_stage2_sample("right-group", stage3_right_group_source, stage3_right_group_ir, ["add i32 2, 3", "mul i32 1, %rhs"])
        _link_and_run_bootstrap_ir(stage3_right_group_ir, work_dir / "stage3-right-group", 5, work_dir)
        stage3_ternary_source = work_dir / "stage3-ternary-ge.ez"
        stage3_ternary_ge_ir = work_dir / "stage3-ternary-ge.ll"
        stage3_ternary_source.write_text("const main = (): I32 => { return 2 >= 1 ? 5 : 9; };\n", encoding="utf-8")
        compile_stage2_sample("ternary-ge", stage3_ternary_source, stage3_ternary_ge_ir, ["icmp sge i32 2, 1", "select i1 %cond, i32 5, i32 9"])
        _link_and_run_bootstrap_ir(stage3_ternary_ge_ir, work_dir / "stage3-ternary-ge", 5, work_dir)
        stage3_ternary_eq_source = work_dir / "stage3-ternary-eq.ez"
        stage3_ternary_eq_ir = work_dir / "stage3-ternary-eq.ll"
        stage3_ternary_eq_source.write_text("const main = (): I32 => { return 2 == 2 ? 6 : 9; };\n", encoding="utf-8")
        compile_stage2_sample("ternary-eq", stage3_ternary_eq_source, stage3_ternary_eq_ir, ["icmp eq i32 2, 2", "select i1 %cond, i32 6, i32 9"])
        _link_and_run_bootstrap_ir(stage3_ternary_eq_ir, work_dir / "stage3-ternary-eq", 6, work_dir)
        stage3_ternary_variants = [
            ("ne", "2 != 3", "icmp ne i32 2, 3", 7),
            ("lt", "1 < 2", "icmp slt i32 1, 2", 8),
            ("le", "2 <= 2", "icmp sle i32 2, 2", 9),
            ("gt", "3 > 2", "icmp sgt i32 3, 2", 10),
        ]
        for ternary_name, ternary_condition, ternary_needle, ternary_exit_code in stage3_ternary_variants:
            ternary_source = work_dir / f"stage3-ternary-{ternary_name}.ez"
            ternary_ir = work_dir / f"stage3-ternary-{ternary_name}.ll"
            ternary_source.write_text(f"const main = (): I32 => {{ return {ternary_condition} ? {ternary_exit_code} : 99; }};\n", encoding="utf-8")
            compile_stage2_sample(f"ternary-{ternary_name}", ternary_source, ternary_ir, [ternary_needle, f"select i1 %cond, i32 {ternary_exit_code}, i32 99"])
            _link_and_run_bootstrap_ir(ternary_ir, work_dir / f"stage3-ternary-{ternary_name}", ternary_exit_code, work_dir)
        stage3_block_ternary_source = work_dir / "stage3-block-ternary.ez"
        stage3_block_ternary_ir = work_dir / "stage3-block-ternary.ll"
        stage3_block_ternary_source.write_text("const main = (): I32 => { (1 == 1) ? { return 5; }; return 9; };\n", encoding="utf-8")
        compile_stage2_sample("block-ternary", stage3_block_ternary_source, stage3_block_ternary_ir, ["icmp eq i32 1, 1", "select i1 %cond, i32 5, i32 9"])
        _link_and_run_bootstrap_ir(stage3_block_ternary_ir, work_dir / "stage3-block-ternary", 5, work_dir)
        stage3_call_source = work_dir / "stage3-call.ez"
        stage3_call_ir = work_dir / "stage3-call.ll"
        stage3_call_source.write_text("const meaning = (): I32 => { return 42; };\nconst main = (): I32 => { const value = meaning(); return value; };\n", encoding="utf-8")
        compile_stage2_sample("call", stage3_call_source, stage3_call_ir, ["define i32 @meaning()", "call i32 @meaning()"])
        _link_and_run_bootstrap_ir(stage3_call_ir, work_dir / "stage3-call", 42, work_dir)
        stage3_local_call_typed_let_source = work_dir / "stage3-local-call-typed-let.ez"
        stage3_local_call_typed_let_ir = work_dir / "stage3-local-call-typed-let.ll"
        stage3_local_call_typed_let_source.write_text(_bootstrap_local_call_typed_let_source(), encoding="utf-8")
        compile_stage2_sample("local-call-typed-let", stage3_local_call_typed_let_source, stage3_local_call_typed_let_ir, ["define i32 @second()", "call i32 @second()"])
        _link_and_run_bootstrap_ir(stage3_local_call_typed_let_ir, work_dir / "stage3-local-call-typed-let", 42, work_dir)
        stage3_local_call_typed_let_copy_source = work_dir / "stage3-local-call-typed-let-copy.ez"
        stage3_local_call_typed_let_copy_ir = work_dir / "stage3-local-call-typed-let-copy.ll"
        stage3_local_call_typed_let_copy_source.write_text(_bootstrap_local_call_typed_let_copy_source(), encoding="utf-8")
        compile_stage2_sample("local-call-typed-let-copy", stage3_local_call_typed_let_copy_source, stage3_local_call_typed_let_copy_ir, ["define i32 @second()", "call i32 @second()"])
        _link_and_run_bootstrap_ir(stage3_local_call_typed_let_copy_ir, work_dir / "stage3-local-call-typed-let-copy", 42, work_dir)
        stage3_local_call_typed_let_copy_binary_source = work_dir / "stage3-local-call-typed-let-copy-binary.ez"
        stage3_local_call_typed_let_copy_binary_ir = work_dir / "stage3-local-call-typed-let-copy-binary.ll"
        stage3_local_call_typed_let_copy_binary_source.write_text(_bootstrap_local_call_typed_let_copy_binary_source(), encoding="utf-8")
        compile_stage2_sample("local-call-typed-let-copy-binary", stage3_local_call_typed_let_copy_binary_source, stage3_local_call_typed_let_copy_binary_ir, ["call i32 @second()", "add i32 %call, 2"])
        _link_and_run_bootstrap_ir(stage3_local_call_typed_let_copy_binary_ir, work_dir / "stage3-local-call-typed-let-copy-binary", 42, work_dir)
        stage3_local_call_typed_let_copy_ternary_source = work_dir / "stage3-local-call-typed-let-copy-ternary.ez"
        stage3_local_call_typed_let_copy_ternary_ir = work_dir / "stage3-local-call-typed-let-copy-ternary.ll"
        stage3_local_call_typed_let_copy_ternary_source.write_text(_bootstrap_local_call_typed_let_copy_ternary_source(), encoding="utf-8")
        compile_stage2_sample("local-call-typed-let-copy-ternary", stage3_local_call_typed_let_copy_ternary_source, stage3_local_call_typed_let_copy_ternary_ir, ["call i32 @second()", "icmp sge i32 %call, 40", "select i1 %cond, i32 7, i32 3"])
        _link_and_run_bootstrap_ir(stage3_local_call_typed_let_copy_ternary_ir, work_dir / "stage3-local-call-typed-let-copy-ternary", 7, work_dir)
        stage3_local_call_typed_let_copy_ternary_variants = [
            ("eq", "==", 40, 11, "icmp eq i32 %call, 40"),
            ("ne", "!=", 41, 12, "icmp ne i32 %call, 41"),
            ("lt", "<", 41, 13, "icmp slt i32 %call, 41"),
            ("le", "<=", 40, 14, "icmp sle i32 %call, 40"),
            ("gt", ">", 39, 15, "icmp sgt i32 %call, 39"),
        ]
        for ternary_name, ternary_operator, ternary_right, ternary_then, ternary_needle in stage3_local_call_typed_let_copy_ternary_variants:
            ternary_source = work_dir / f"stage3-local-call-typed-let-copy-ternary-{ternary_name}.ez"
            ternary_ir = work_dir / f"stage3-local-call-typed-let-copy-ternary-{ternary_name}.ll"
            ternary_source.write_text(_bootstrap_local_call_typed_let_copy_ternary_variant_source(ternary_operator, ternary_right, ternary_then), encoding="utf-8")
            compile_stage2_sample(f"local-call-typed-let-copy-ternary-{ternary_name}", ternary_source, ternary_ir, ["call i32 @second()", ternary_needle, f"select i1 %cond, i32 {ternary_then}, i32 3"])
            _link_and_run_bootstrap_ir(ternary_ir, work_dir / f"stage3-local-call-typed-let-copy-ternary-{ternary_name}", ternary_then, work_dir)
        stage3_call_logical_source = work_dir / "stage3-call-logical.ez"
        stage3_call_logical_ir = work_dir / "stage3-call-logical.ll"
        stage3_call_logical_source.write_text("const isAlpha = (): I32 => { return 1; };\nconst isDigit = (): I32 => { return 0; };\nconst main = (): I32 => { return isAlpha() || isDigit(); };\n", encoding="utf-8")
        compile_stage2_sample("call-logical", stage3_call_logical_source, stage3_call_logical_ir, ["define i32 @isAlpha()", "define i32 @isDigit()", "call i32 @isAlpha()", "call i32 @isDigit()", "or i1 %leftCond, %rightCond", "zext i1 %cond to i32"])
        _link_and_run_bootstrap_ir(stage3_call_logical_ir, work_dir / "stage3-call-logical", 1, work_dir)
        stage3_call_member_compare_source = work_dir / "stage3-call-member-compare.ez"
        stage3_call_member_compare_ir = work_dir / "stage3-call-member-compare.ll"
        stage3_call_member_compare_source.write_text("const readKind = (value: I32): I32 => { return 2; }; const main = (): Bool => { return readKind(value = 1).kind != symbolMissing; };\n", encoding="utf-8")
        compile_stage2_sample("call-member-compare", stage3_call_member_compare_source, stage3_call_member_compare_ir, ["define i32 @readKind(i32 %value)", "call i32 @readKind(i32 1)", "icmp ne i32 %call, 0", "zext i1 %cond to i32"])
        _link_and_run_bootstrap_ir(stage3_call_member_compare_ir, work_dir / "stage3-call-member-compare", 1, work_dir)
        stage3_two_param_call_member_compare_source = work_dir / "stage3-two-param-call-member-compare.ez"
        stage3_two_param_call_member_compare_ir = work_dir / "stage3-two-param-call-member-compare.ll"
        stage3_two_param_call_member_compare_source.write_text(_bootstrap_two_param_call_member_compare_source(), encoding="utf-8")
        compile_stage2_sample("two-param-call-member-compare", stage3_two_param_call_member_compare_source, stage3_two_param_call_member_compare_ir, ["define i32 @requireSymbol(i32 %result, i8* %name)", "define i32 @hasSymbol(i32 %result, i8* %name)", "call i32 @requireSymbol(i32 %result, i8* %name)", "zext i1 %cond to i32"])
        stage3_two_param_direct_call_source = work_dir / "stage3-two-param-direct-call.ez"
        stage3_two_param_direct_call_ir = work_dir / "stage3-two-param-direct-call.ll"
        stage3_two_param_direct_call_source.write_text(_bootstrap_two_param_direct_call_source(), encoding="utf-8")
        compile_stage2_sample("two-param-direct-call", stage3_two_param_direct_call_source, stage3_two_param_direct_call_ir, ["@.str.arg.name = private unnamed_addr constant [5 x i8]", 'c"main\\00"', "define i32 @requireSymbol(i32 %result, i8* %name)", "call i32 @requireSymbol(i32 2, i8* %nameArg)", "ret i32 %tmp"])
        _link_and_run_bootstrap_ir(stage3_two_param_direct_call_ir, work_dir / "stage3-two-param-direct-call", 2, work_dir)
        stage3_three_param_direct_call_source = work_dir / "stage3-three-param-direct-call.ez"
        stage3_three_param_direct_call_ir = work_dir / "stage3-three-param-direct-call.ll"
        stage3_three_param_direct_call_source.write_text(_bootstrap_three_param_direct_call_source(), encoding="utf-8")
        compile_stage2_sample("three-param-direct-call", stage3_three_param_direct_call_source, stage3_three_param_direct_call_ir, _bootstrap_three_param_direct_call_needles())
        _link_and_run_bootstrap_ir(stage3_three_param_direct_call_ir, work_dir / "stage3-three-param-direct-call", 1, work_dir)
        stage3_three_param_success_direct_call_source = work_dir / "stage3-three-param-success-direct-call.ez"
        stage3_three_param_success_direct_call_ir = work_dir / "stage3-three-param-success-direct-call.ll"
        stage3_three_param_success_direct_call_source.write_text(_bootstrap_three_param_success_direct_call_source(), encoding="utf-8")
        compile_stage2_sample("three-param-success-direct-call", stage3_three_param_success_direct_call_source, stage3_three_param_success_direct_call_ir, _bootstrap_three_param_success_direct_call_needles())
        _link_and_run_bootstrap_ir(stage3_three_param_success_direct_call_ir, work_dir / "stage3-three-param-success-direct-call", 0, work_dir)
        stage3_three_param_member_str_direct_call_source = work_dir / "stage3-three-param-member-str-direct-call.ez"
        stage3_three_param_member_str_direct_call_ir = work_dir / "stage3-three-param-member-str-direct-call.ll"
        stage3_three_param_member_str_direct_call_source.write_text(_bootstrap_three_param_member_str_direct_call_source(), encoding="utf-8")
        compile_stage2_sample("three-param-member-str-direct-call", stage3_three_param_member_str_direct_call_source, stage3_three_param_member_str_direct_call_ir, _bootstrap_three_param_member_str_direct_call_needles())
        _link_and_run_bootstrap_ir(stage3_three_param_member_str_direct_call_ir, work_dir / "stage3-three-param-member-str-direct-call", 0, work_dir)
        stage3_two_str_param_forwarded_direct_call_source = work_dir / "stage3-two-str-param-forwarded-direct-call.ez"
        stage3_two_str_param_forwarded_direct_call_ir = work_dir / "stage3-two-str-param-forwarded-direct-call.ll"
        stage3_two_str_param_forwarded_direct_call_source.write_text(_bootstrap_main_two_str_param_forwarded_direct_call_source(), encoding="utf-8")
        compile_stage2_sample("two-str-param-forwarded-direct-call", stage3_two_str_param_forwarded_direct_call_source, stage3_two_str_param_forwarded_direct_call_ir, _bootstrap_main_two_str_param_forwarded_direct_call_needles())
        _link_and_run_bootstrap_ir(stage3_two_str_param_forwarded_direct_call_ir, work_dir / "stage3-two-str-param-forwarded-direct-call", 7, work_dir)
        stage3_two_str_param_forwarded_emit_result_call_source = work_dir / "stage3-two-str-param-forwarded-emit-result-call.ez"
        stage3_two_str_param_forwarded_emit_result_call_ir = work_dir / "stage3-two-str-param-forwarded-emit-result-call.ll"
        stage3_two_str_param_forwarded_emit_result_call_source.write_text(_bootstrap_main_two_str_param_forwarded_emit_result_call_source(), encoding="utf-8")
        compile_stage2_sample("two-str-param-forwarded-emit-result-call", stage3_two_str_param_forwarded_emit_result_call_source, stage3_two_str_param_forwarded_emit_result_call_ir, _bootstrap_main_two_str_param_forwarded_emit_result_call_needles())
        _link_and_run_bootstrap_ir(stage3_two_str_param_forwarded_emit_result_call_ir, work_dir / "stage3-two-str-param-forwarded-emit-result-call", 0, work_dir)
        stage3_two_str_param_forwarded_emit_result_call_failure_source = work_dir / "stage3-two-str-param-forwarded-emit-result-call-failure.ez"
        stage3_two_str_param_forwarded_emit_result_call_failure_ir = work_dir / "stage3-two-str-param-forwarded-emit-result-call-failure.ll"
        stage3_two_str_param_forwarded_emit_result_call_failure_source.write_text(_bootstrap_main_two_str_param_forwarded_emit_result_call_failure_source(), encoding="utf-8")
        compile_stage2_sample("two-str-param-forwarded-emit-result-call-failure", stage3_two_str_param_forwarded_emit_result_call_failure_source, stage3_two_str_param_forwarded_emit_result_call_failure_ir, _bootstrap_main_two_str_param_forwarded_emit_result_call_failure_needles())
        _link_and_run_bootstrap_ir(stage3_two_str_param_forwarded_emit_result_call_failure_ir, work_dir / "stage3-two-str-param-forwarded-emit-result-call-failure", 1, work_dir)
        stage3_guard_call_return_source = work_dir / "stage3-guard-call-return.ez"
        stage3_guard_call_return_ir = work_dir / "stage3-guard-call-return.ll"
        stage3_guard_call_return_source.write_text("struct Symbol { kind: I32; }; const emptySymbol = (): I32 => { return 0; }; const main = (): I32 => { const symbol = Symbol(kind = 2); (symbol.kind != symbolConst) ? { return emptySymbol(); }; return symbol; };\n", encoding="utf-8")
        compile_stage2_sample("guard-call-return", stage3_guard_call_return_source, stage3_guard_call_return_ir, ["icmp ne i32 2, 2", "select i1 %cond, i32 0, i32 2"])
        _link_and_run_bootstrap_ir(stage3_guard_call_return_ir, work_dir / "stage3-guard-call-return", 2, work_dir)
        stage3_negated_member_guard_return_source = work_dir / "stage3-negated-member-guard-return.ez"
        stage3_negated_member_guard_return_ir = work_dir / "stage3-negated-member-guard-return.ll"
        stage3_negated_member_guard_return_source.write_text("struct Result { ok: Bool; }; const emptySymbol = (): I32 => { return 0; }; const makeSymbolMembers = (): I32 => { return 2; }; const main = (): I32 => { const result = Result(ok = true); (!result.ok) ? { return emptySymbol(); }; return makeSymbolMembers(); };\n", encoding="utf-8")
        compile_stage2_sample("negated-member-guard-return", stage3_negated_member_guard_return_source, stage3_negated_member_guard_return_ir, ["icmp eq i32 1, 0", "select i1 %cond, i32 0, i32 2"])
        _link_and_run_bootstrap_ir(stage3_negated_member_guard_return_ir, work_dir / "stage3-negated-member-guard-return", 2, work_dir)
        stage3_nested_member_guard_return_source = work_dir / "stage3-nested-member-guard-return.ez"
        stage3_nested_member_guard_return_ir = work_dir / "stage3-nested-member-guard-return.ll"
        stage3_nested_member_guard_return_source.write_text(_bootstrap_nested_member_guard_return_source(), encoding="utf-8")
        compile_stage2_sample("nested-member-guard-return", stage3_nested_member_guard_return_source, stage3_nested_member_guard_return_ir, ["icmp eq i32 3, 3", "select i1 %cond, i32 2, i32 0"])
        _link_and_run_bootstrap_ir(stage3_nested_member_guard_return_ir, work_dir / "stage3-nested-member-guard-return", 2, work_dir)
        stage3_nested_member_multi_branch_guard_return_source = work_dir / "stage3-nested-member-multi-branch-guard-return.ez"
        stage3_nested_member_multi_branch_guard_return_ir = work_dir / "stage3-nested-member-multi-branch-guard-return.ll"
        stage3_nested_member_multi_branch_guard_return_source.write_text(_bootstrap_nested_member_multi_branch_guard_return_source(), encoding="utf-8")
        compile_stage2_sample("nested-member-multi-branch-guard-return", stage3_nested_member_multi_branch_guard_return_source, stage3_nested_member_multi_branch_guard_return_ir, ["icmp eq i32 4, 3", "icmp eq i32 4, 4", "or i1 %leftCond, %rightCond", "select i1 %cond, i32 2, i32 0"])
        _link_and_run_bootstrap_ir(stage3_nested_member_multi_branch_guard_return_ir, work_dir / "stage3-nested-member-multi-branch-guard-return", 2, work_dir)
        stage3_nested_member_full_branch_guard_return_source = work_dir / "stage3-nested-member-full-branch-guard-return.ez"
        stage3_nested_member_full_branch_guard_return_ir = work_dir / "stage3-nested-member-full-branch-guard-return.ll"
        stage3_nested_member_full_branch_guard_return_source.write_text(_bootstrap_nested_member_full_branch_guard_return_source(), encoding="utf-8")
        compile_stage2_sample("nested-member-full-branch-guard-return", stage3_nested_member_full_branch_guard_return_source, stage3_nested_member_full_branch_guard_return_ir, ["icmp eq i32 14, 14", "or i1 %cond0123, %cond45", "select i1 %cond, i32 2, i32 0"])
        _link_and_run_bootstrap_ir(stage3_nested_member_full_branch_guard_return_ir, work_dir / "stage3-nested-member-full-branch-guard-return", 2, work_dir)
        stage3_dict_guard_return_source = work_dir / "stage3-dict-guard-return.ez"
        stage3_dict_guard_return_ir = work_dir / "stage3-dict-guard-return.ll"
        stage3_dict_guard_return_source.write_text(_bootstrap_dict_guard_return_source(), encoding="utf-8")
        compile_stage2_sample("dict-guard-return", stage3_dict_guard_return_source, stage3_dict_guard_return_ir, ["icmp ne i32 2, 0", "select i1 %cond, i32 2, i32 0"])
        _link_and_run_bootstrap_ir(stage3_dict_guard_return_ir, work_dir / "stage3-dict-guard-return", 2, work_dir)
        stage3_generic_member_call_bool_return_source = work_dir / "stage3-generic-member-call-bool-return.ez"
        stage3_generic_member_call_bool_return_ir = work_dir / "stage3-generic-member-call-bool-return.ll"
        stage3_generic_member_call_bool_return_source.write_text(_bootstrap_generic_member_call_bool_return_source(), encoding="utf-8")
        compile_stage2_sample("generic-member-call-bool-return", stage3_generic_member_call_bool_return_source, stage3_generic_member_call_bool_return_ir, ["icmp ne i32 1, 0", "select i1 %cond, i32 1, i32 0"])
        _link_and_run_bootstrap_ir(stage3_generic_member_call_bool_return_ir, work_dir / "stage3-generic-member-call-bool-return", 1, work_dir)
        stage3_generic_param_member_call_bool_return_source = work_dir / "stage3-generic-param-member-call-bool-return.ez"
        stage3_generic_param_member_call_bool_return_ir = work_dir / "stage3-generic-param-member-call-bool-return.ll"
        stage3_generic_param_member_call_bool_return_source.write_text(_bootstrap_generic_member_call_bool_return_source_for("paramNames", False), encoding="utf-8")
        compile_stage2_sample("generic-param-member-call-bool-return", stage3_generic_param_member_call_bool_return_source, stage3_generic_param_member_call_bool_return_ir, ["icmp ne i32 0, 0", "select i1 %cond, i32 1, i32 0"])
        _link_and_run_bootstrap_ir(stage3_generic_param_member_call_bool_return_ir, work_dir / "stage3-generic-param-member-call-bool-return", 0, work_dir)
        stage3_generic_local_member_call_bool_return_source = work_dir / "stage3-generic-local-member-call-bool-return.ez"
        stage3_generic_local_member_call_bool_return_ir = work_dir / "stage3-generic-local-member-call-bool-return.ll"
        stage3_generic_local_member_call_bool_return_source.write_text(_bootstrap_generic_member_call_bool_return_source_for("localNames", True), encoding="utf-8")
        compile_stage2_sample("generic-local-member-call-bool-return", stage3_generic_local_member_call_bool_return_source, stage3_generic_local_member_call_bool_return_ir, ["icmp ne i32 1, 0", "select i1 %cond, i32 1, i32 0"])
        _link_and_run_bootstrap_ir(stage3_generic_local_member_call_bool_return_ir, work_dir / "stage3-generic-local-member-call-bool-return", 1, work_dir)
        stage3_many_calls_source = work_dir / "stage3-local-many-calls.ez"
        stage3_many_calls_ir = work_dir / "stage3-local-many-calls.ll"
        stage3_many_calls_source.write_text(_bootstrap_many_local_calls_source(), encoding="utf-8")
        compile_stage2_sample("local-many-calls", stage3_many_calls_source, stage3_many_calls_ir, ["define i32 @finalCall()", "call i32 @finalCall()"])
        _link_and_run_bootstrap_ir(stage3_many_calls_ir, work_dir / "stage3-local-many-calls", 42, work_dir)
        stage3_many_let_calls_source = work_dir / "stage3-local-many-let-calls.ez"
        stage3_many_let_calls_ir = work_dir / "stage3-local-many-let-calls.ll"
        stage3_many_let_calls_source.write_text(_bootstrap_many_local_calls_source(local_keyword="let"), encoding="utf-8")
        compile_stage2_sample("local-many-let-calls", stage3_many_let_calls_source, stage3_many_let_calls_ir, ["define i32 @finalCall()", "call i32 @finalCall()"])
        _link_and_run_bootstrap_ir(stage3_many_let_calls_ir, work_dir / "stage3-local-many-let-calls", 42, work_dir)
        stage3_many_ints_source = work_dir / "stage3-local-many-ints.ez"
        stage3_many_ints_ir = work_dir / "stage3-local-many-ints.ll"
        stage3_many_ints_source.write_text(_bootstrap_many_local_ints_source(), encoding="utf-8")
        compile_stage2_sample("local-many-ints", stage3_many_ints_source, stage3_many_ints_ir, ["ret i32 40"])
        _link_and_run_bootstrap_ir(stage3_many_ints_ir, work_dir / "stage3-local-many-ints", 40, work_dir)
        stage3_call_binary_source = work_dir / "stage3-call-binary.ez"
        stage3_call_binary_ir = work_dir / "stage3-call-binary.ll"
        stage3_call_binary_source.write_text("const meaning = (): I32 => { return 40; };\nconst main = (): I32 => { const value = meaning(); return value + 2; };\n", encoding="utf-8")
        compile_stage2_sample("call-binary", stage3_call_binary_source, stage3_call_binary_ir, ["call i32 @meaning()", "add i32 %call, 2"])
        _link_and_run_bootstrap_ir(stage3_call_binary_ir, work_dir / "stage3-call-binary", 42, work_dir)
        stage3_call_ternary_source = work_dir / "stage3-call-ternary.ez"
        stage3_call_ternary_ir = work_dir / "stage3-call-ternary.ll"
        stage3_call_ternary_source.write_text("const meaning = (): I32 => { return 40; };\nconst main = (): I32 => { const value = meaning(); return value >= 40 ? 7 : 3; };\n", encoding="utf-8")
        compile_stage2_sample("call-ternary", stage3_call_ternary_source, stage3_call_ternary_ir, ["call i32 @meaning()", "icmp sge i32 %call, 40", "select i1 %cond, i32 7, i32 3"])
        _link_and_run_bootstrap_ir(stage3_call_ternary_ir, work_dir / "stage3-call-ternary", 7, work_dir)
        stage3_call_ternary_eq_source = work_dir / "stage3-call-ternary-eq.ez"
        stage3_call_ternary_eq_ir = work_dir / "stage3-call-ternary-eq.ll"
        stage3_call_ternary_eq_source.write_text("const meaning = (): I32 => { return 42; };\nconst main = (): I32 => { const value = meaning(); return value == 42 ? 11 : 3; };\n", encoding="utf-8")
        compile_stage2_sample("call-ternary-eq", stage3_call_ternary_eq_source, stage3_call_ternary_eq_ir, ["call i32 @meaning()", "icmp eq i32 %call, 42", "select i1 %cond, i32 11, i32 3"])
        _link_and_run_bootstrap_ir(stage3_call_ternary_eq_ir, work_dir / "stage3-call-ternary-eq", 11, work_dir)
        stage3_call_ternary_variants = [
            ("ne", "const meaning = (): I32 => { return 41; };\nconst main = (): I32 => { const value = meaning(); return value != 42 ? 12 : 3; };\n", "icmp ne i32 %call, 42", 12),
            ("lt", "const meaning = (): I32 => { return 39; };\nconst main = (): I32 => { const value = meaning(); return value < 40 ? 13 : 3; };\n", "icmp slt i32 %call, 40", 13),
            ("le", "const meaning = (): I32 => { return 40; };\nconst main = (): I32 => { const value = meaning(); return value <= 40 ? 14 : 3; };\n", "icmp sle i32 %call, 40", 14),
            ("gt", "const meaning = (): I32 => { return 41; };\nconst main = (): I32 => { const value = meaning(); return value > 40 ? 15 : 3; };\n", "icmp sgt i32 %call, 40", 15),
        ]
        for call_ternary_name, call_ternary_source_text, call_ternary_needle, call_ternary_exit_code in stage3_call_ternary_variants:
            call_ternary_source = work_dir / f"stage3-call-ternary-{call_ternary_name}.ez"
            call_ternary_ir = work_dir / f"stage3-call-ternary-{call_ternary_name}.ll"
            call_ternary_source.write_text(call_ternary_source_text, encoding="utf-8")
            compile_stage2_sample(f"call-ternary-{call_ternary_name}", call_ternary_source, call_ternary_ir, ["call i32 @meaning()", call_ternary_needle, f"select i1 %cond, i32 {call_ternary_exit_code}, i32 3"])
            _link_and_run_bootstrap_ir(call_ternary_ir, work_dir / f"stage3-call-ternary-{call_ternary_name}", call_ternary_exit_code, work_dir)
        stage3_nine_source = work_dir / "stage3-return-nine.ez"
        stage3_nine_ir = work_dir / "stage3-return-nine.ll"
        stage3_nine_source.write_text("const main = (): I32 => { return 9; };\n", encoding="utf-8")
        compile_stage2_sample("return-nine", stage3_nine_source, stage3_nine_ir, ["ret i32 9"])
        _link_and_run_bootstrap_ir(stage3_nine_ir, work_dir / "stage3-return-nine", 9, work_dir)
        unsupported_source = work_dir / "stage3-unsupported.ez"
        unsupported_output = work_dir / "stage3-unsupported.ll"
        unsupported_source.write_text("const main = (): I32 => { return value; };\n", encoding="utf-8")
        unsupported = subprocess.run([str(stage2), str(unsupported_source), str(unsupported_output)], text=True, capture_output=True)
        if unsupported.stdout:
            print(unsupported.stdout, end="")
        if unsupported.stderr:
            print(unsupported.stderr, end="", file=sys.stderr)
        if unsupported.returncode == 0:
            raise CliError("stage2 未支持源码不应静默生成默认 IR")
        print(f"bootstrap stage2: {stage2}")
        manifest_file = work_dir / "stage1-manifest.txt"
        repeat_manifest_file = work_dir / "stage1-repeat-manifest.txt"
        stage2_manifest_file = work_dir / "stage2-manifest.txt"
        stage2_repeat_manifest_file = work_dir / "stage2-repeat-manifest.txt"
        stage4_manifest_file = work_dir / "stage4-manifest.txt"
        stage4_repeat_manifest_file = work_dir / "stage4-repeat-manifest.txt"
        stage1_artifact_manifest_source = stage1_dir / ".ez-artifacts" / "manifest.tsv"
        stage1_artifact_manifest_file = work_dir / "stage1-artifacts-manifest.tsv"
        bootstrap_artifact_manifest_source = work_dir / ".ez-artifacts" / "manifest.tsv"
        bootstrap_artifact_manifest_file = work_dir / "bootstrap-artifacts-manifest.tsv"
        manifest_text = "\n".join(manifest_lines) + "\n"
        repeat_manifest_text = "\n".join(repeat_manifest_lines) + "\n"
        stage2_manifest_text = "\n".join(stage2_manifest_lines) + "\n"
        stage2_repeat_manifest_text = "\n".join(stage2_repeat_manifest_lines) + "\n"
        stage4_manifest_text = "\n".join(stage4_manifest_lines) + "\n"
        stage4_repeat_manifest_text = "\n".join(stage4_repeat_manifest_lines) + "\n"
        if repeat_manifest_text != manifest_text:
            raise CliError("stage1 manifest 不稳定")
        if stage2_repeat_manifest_text != stage2_manifest_text:
            raise CliError("stage2 manifest 不稳定")
        if stage4_repeat_manifest_text != stage4_manifest_text:
            raise CliError("stage4 manifest 不稳定")
        if not stage1_artifact_manifest_source.exists():
            raise CliError(f"stage1 构建产物 manifest 不存在: {stage1_artifact_manifest_source}")
        if not bootstrap_artifact_manifest_source.exists():
            raise CliError(f"bootstrap 产物 manifest 不存在: {bootstrap_artifact_manifest_source}")
        manifest_file.write_text(manifest_text, encoding="utf-8")
        repeat_manifest_file.write_text(repeat_manifest_text, encoding="utf-8")
        stage2_manifest_file.write_text(stage2_manifest_text, encoding="utf-8")
        stage2_repeat_manifest_file.write_text(stage2_repeat_manifest_text, encoding="utf-8")
        stage4_manifest_file.write_text(stage4_manifest_text, encoding="utf-8")
        stage4_repeat_manifest_file.write_text(stage4_repeat_manifest_text, encoding="utf-8")
        shutil.copy2(stage1_artifact_manifest_source, stage1_artifact_manifest_file)
        shutil.copy2(bootstrap_artifact_manifest_source, bootstrap_artifact_manifest_file)
        print(f"bootstrap manifest: {manifest_file}")
        print(f"bootstrap stage1 artifacts manifest: {stage1_artifact_manifest_file}")
        print(f"bootstrap artifacts manifest: {bootstrap_artifact_manifest_file}")
        print(f"bootstrap stage2 manifest: {stage2_manifest_file}")
        print(f"bootstrap stage4 manifest: {stage4_manifest_file}")
        print("bootstrap check: stage0 -> stage1 ok")
        print(f"stage1: {stage1}")
        return 0
    finally:
        if cleanup is not None:
            cleanup.cleanup()


def cmd_release(args) -> int:
    config = load_project(args.project, require_main=False)
    _validate_semver(config.version, "project.version")
    if not config.registry:
        raise CliError("release 需要 [project].registry")
    if not config.public:
        raise CliError("public = false 的包不能发布")
    package_name = f"{config.name}-{config.version}.zip"
    if args.dry_run:
        print(f"release dry-run {config.name} {config.version} -> {config.registry}")
        return 0
    package_data = _create_release_package(config)
    destination = _publish_release_package(config, package_name, package_data)
    print(f"released {config.name} {config.version} {destination}")
    return 0


def find_project(start: str | Path | None = None) -> Path | None:
    start_path = Path.cwd() if start is None else Path(start).expanduser()
    start_path = start_path.resolve()
    if start_path.is_file():
        start_path = start_path.parent
    for directory in (start_path, *start_path.parents):
        candidate = directory / "project.toml"
        if candidate.exists():
            return candidate.resolve()
    return None


def _resolve_project_file(path: str | Path | None) -> Path:
    if path is None:
        project_path = find_project()
        if project_path is None:
            raise CliError("未找到 project.toml，请先执行 ez init")
        return project_path
    project_path = Path(path).expanduser()
    if not project_path.is_absolute():
        project_path = Path.cwd() / project_path
    project_path = project_path.resolve()
    if project_path.is_dir():
        project_path = project_path / "project.toml"
    return project_path


def load_project(path: str | Path | None, *, require_main: bool) -> ProjectConfig:
    if tomllib is None:
        raise CliError("当前 Python 缺少 tomllib，请使用 Python 3.11+ 或安装 tomli")
    project_path = _resolve_project_file(path)
    if not project_path.exists():
        raise CliError(f"project.toml 不存在: {project_path}")
    with project_path.open("rb") as f:
        data = tomllib.load(f)
    root = project_path.parent
    project = data.get("project")
    if not isinstance(project, dict):
        raise CliError("缺少 [project]")
    name = _required_str(project, "name", "project.name")
    version = _required_str(project, "version", "project.version")
    description = project.get("description", "")
    if description is not None and not isinstance(description, str):
        raise CliError("project.description 必须是字符串")
    _validate_semver(version, "project.version")
    optimize = int(project.get("optimize", 2))
    if optimize < 0 or optimize > 3:
        raise CliError("project.optimize 必须在 0..3 之间")
    public = bool(project.get("public", True))
    registry = project.get("registry")
    main_value = project.get("main")
    main = _resolve_path(root, main_value) if isinstance(main_value, str) else None
    if main is None and require_main:
        main = _discover_default_main(root)
    if require_main:
        if main is None:
            raise CliError("未找到入口文件；请添加 src/main.ez、src/index.ez，或在 [project].main 中指定入口")
        if not main.exists():
            raise CliError(f"入口文件不存在: {main}")
    outputs = _parse_outputs(data.get("output"), root)
    extern_search_paths = _parse_extern_config(data.get("extern"), root)
    log_compile_min_level = _parse_log_config(data.get("log"))
    return ProjectConfig(
        path=project_path,
        root=root,
        name=name,
        version=version,
        description=description or "",
        main=main,
        optimize=optimize,
        public=public,
        registry=registry if isinstance(registry, str) else None,
        outputs=outputs[0],
        deps={k: str(v) for k, v in data.get("deps", {}).items()},
        extern_search_paths=extern_search_paths,
        workspace_members=list(data.get("workspace", {}).get("members", [])),
        plugins=_parse_plugins(data.get("plugins", [])),
        log_compile_min_level=log_compile_min_level,
        warnings=outputs[1],
    )


def _discover_default_main(root: Path) -> Path | None:
    matches = [_resolve_path(root, candidate) for candidate in DEFAULT_ENTRY_CANDIDATES if _resolve_path(root, candidate).exists()]
    if len(matches) > 1:
        names = ", ".join(str(path.relative_to(root)) for path in matches)
        raise CliError(f"发现多个默认入口文件: {names}；请在 [project].main 中指定一个")
    return matches[0] if matches else None


def _parse_log_config(raw_log) -> int | None:
    if raw_log is None:
        return None
    if not isinstance(raw_log, dict):
        raise CliError("[log] 必须是表")
    value = raw_log.get("compile_min_level")
    if value is None:
        return None
    level = int(value)
    if level < 0 or level > 4:
        raise CliError("log.compile_min_level 必须在 0..4 之间")
    return level


def _parse_plugins(raw_plugins) -> list[PluginConfig]:
    if raw_plugins is None:
        return []
    if not isinstance(raw_plugins, list):
        raise CliError("[[plugins]] 必须是表数组")
    plugins: list[PluginConfig] = []
    for raw in raw_plugins:
        if not isinstance(raw, dict):
            raise CliError("[[plugins]] 必须是表")
        name = _required_str(raw, "name", "plugins.name")
        args = raw.get("args", [])
        if not isinstance(args, list) or any(not isinstance(arg, str) for arg in args):
            raise CliError("plugins.args 必须是字符串数组")
        plugins.append(PluginConfig(name=name, args=list(args)))
    return plugins



def _parse_outputs(raw_outputs, root: Path) -> tuple[list[OutputConfig], list[str]]:
    warnings: list[str] = []
    if raw_outputs is None:
        raw_outputs = [{"arch": _native_arch(), "os": _native_os(), "dir": "dist"}]
    if not isinstance(raw_outputs, list) or not raw_outputs:
        raise CliError("[[output]] 必须至少配置一个输出目标")
    outputs: list[OutputConfig] = []
    for raw in raw_outputs:
        if not isinstance(raw, dict):
            raise CliError("[[output]] 必须是表")
        arch = _required_str(raw, "arch", "output.arch")
        if arch == "wasm":
            warnings.append("arch 'wasm' is deprecated; use 'wasm32'")
            arch = "wasm32"
        os_name = _required_str(raw, "os", "output.os")
        if arch not in VALID_ARCHES:
            raise CliError(f"不支持的 arch: {arch}")
        if os_name not in VALID_OSES:
            raise CliError(f"不支持的 os: {os_name}")
        triple = _target_triple(arch, os_name)
        out_dir = _resolve_path(root, str(raw.get("dir", "dist")))
        sdk_value = raw.get("sdk")
        sdk = _resolve_path(root, sdk_value) if isinstance(sdk_value, str) else None
        if os_name in {"android", "ios"} and sdk is None:
            warnings.append(f"{os_name} target has no output.sdk; platform SDK integration will be unavailable")
        if sdk is not None and not sdk.exists():
            raise CliError(f"output.sdk 路径不存在: {sdk}")
        outputs.append(OutputConfig(arch=arch, os=os_name, dir=out_dir, triple=triple, sdk=sdk))
    return outputs, warnings


def _parse_extern_config(raw_extern, root: Path) -> dict[str, list[Path]]:
    """解析 [extern] 与 [extern.<platform>] 的搜索路径。"""
    result: dict[str, list[Path]] = {"*": []}
    if raw_extern is None:
        return result
    if not isinstance(raw_extern, dict):
        raise CliError("[extern] 必须是表")

    def parse_paths(value, label: str) -> list[Path]:
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
            raise CliError(f"{label}.search_paths 必须是字符串数组")
        return [_resolve_path(root, item) for item in value]

    result["*"] = parse_paths(raw_extern.get("search_paths"), "extern")
    for os_name in VALID_OSES:
        section = raw_extern.get(os_name)
        if section is None:
            continue
        if not isinstance(section, dict):
            raise CliError(f"[extern.{os_name}] 必须是表")
        result[os_name] = parse_paths(section.get("search_paths"), f"extern.{os_name}")
    return result


def discover_sources(config: ProjectConfig) -> list[Path]:
    if config.main is None:
        return []
    return _discover_sources_from(config, config.main)


def _discover_sources_from(config: ProjectConfig, entry: Path) -> list[Path]:
    ordered: list[Path] = []
    visiting: set[Path] = set()
    visited: set[Path] = set()

    def visit(path: Path):
        path = path.resolve()
        if path in visited:
            return
        if path in visiting:
            raise CliError(f"import 循环依赖: {path}")
        if not path.exists():
            raise CliError(f"import 路径不存在: {path}")
        visiting.add(path)
        source = path.read_text(encoding="utf-8")
        for import_path in IMPORT_RE.findall(source):
            visit(_resolve_import(path.parent, import_path, config))
        visiting.remove(path)
        visited.add(path)
        ordered.append(path)

    visit(entry)
    return ordered


def _compile_source_plan(config: ProjectConfig, compile_target: str, source_plan: list[Path], base_dir: Path,
                         target_arch: str | None = None, ensure_entrypoint: bool = False,
                         plugins: list[LoadedPlugin] | None = None, output: OutputConfig | None = None,
                         build_context: dict[str, Any] | None = None):
    analyze, compile_source = _load_compiler_modules()
    source = _merge_source_plan(config, source_plan)
    if plugins is not None and output is not None:
        source = _run_transformer_hooks(
            plugins,
            build_context or _plugin_context(config, output, source_plan),
            source,
        )
    analyzer = analyze(
        source,
        base_dir=base_dir,
        compile_target=compile_target,
        allow_top_level_return=ensure_entrypoint,
    )
    if plugins is not None and output is not None:
        context = dict(build_context or _plugin_context(config, output, source_plan))
        context.update(
            {
                "stage": "after_analyze",
                "analysis_error_count": len(analyzer.symbols.errors),
                "source_count": len(source_plan),
            }
        )
        _run_plugin_hook(plugins, "after_analyze", context)
    if analyzer.symbols.has_errors():
        resolved_errors = _resolve_extern_errors(analyzer.symbols.errors, config, compile_target, base_dir)
        if resolved_errors:
            raise CliError("语义错误: " + "; ".join(resolved_errors))
    module, errors, libs = compile_source(
        source,
        module_name=config.name,
        compile_target=compile_target,
        target_arch=target_arch,
        log_compile_min_level=config.log_compile_min_level,
        ensure_entrypoint=ensure_entrypoint,
        base_dir=base_dir,
        source_name=source_plan[-1] if source_plan else None,
    )
    errors = _resolve_extern_errors(errors, config, compile_target, base_dir)
    if errors:
        raise CliError("编译错误: " + "; ".join(errors))
    libs = _resolve_extern_libs(libs, config, compile_target, base_dir)
    return module, libs


def _plugin_context(config: ProjectConfig, output: OutputConfig, source_plan: list[Path]) -> dict[str, Any]:
    return {
        "project": config.name,
        "version": config.version,
        "description": config.description,
        "root": str(config.root),
        "project_file": str(config.path),
        "main": str(config.main) if config.main is not None else None,
        "optimize": config.optimize,
        "output": {
            "arch": output.arch,
            "os": output.os,
            "dir": str(output.dir),
            "triple": output.triple,
            "sdk": str(output.sdk) if output.sdk is not None else None,
        },
        "sources": [str(path) for path in source_plan],
        "emit": _make_build_emitter(output.dir),
    }


def _make_build_emitter(output_dir: Path):
    artifact_dir = output_dir / ".ez-artifacts"

    def emit_artifact(*, name: str, content: str | None = None, data: bytes | None = None, kind: str = "text") -> str:
        if not isinstance(name, str) or name == "":
            raise CliError("emit.name 必须是非空字符串")
        if kind not in {"text", "ir", "object", "executable", "sdk"}:
            raise CliError(f"emit.kind 不支持: {kind}")
        if content is not None and data is not None:
            raise CliError("emit 不能同时接收 content 和 data")
        target = (artifact_dir / name).resolve()
        artifact_root = artifact_dir.resolve()
        if target != artifact_root and artifact_root not in target.parents:
            raise CliError(f"emit 产物路径越界: {name}")
        target.parent.mkdir(parents=True, exist_ok=True)
        if data is not None:
            target.write_bytes(data)
        else:
            target.write_text(content or "", encoding="utf-8")
        _record_build_artifact(output_dir, kind, target)
        return str(target)

    return emit_artifact


def _reset_build_artifact_manifest(output_dir: Path) -> None:
    manifest = output_dir / ".ez-artifacts" / "manifest.tsv"
    if manifest.exists():
        manifest.unlink()


def _record_build_artifact(output_dir: Path, kind: str, path: Path) -> None:
    if kind not in {"text", "ir", "object", "executable", "sdk"}:
        raise CliError(f"emit.kind 不支持: {kind}")
    artifact_root = (output_dir / ".ez-artifacts").resolve()
    target = path.resolve()
    artifact_root.mkdir(parents=True, exist_ok=True)
    try:
        relative = target.relative_to(artifact_root).as_posix()
    except ValueError:
        relative = os.path.relpath(target, artifact_root)
    manifest = artifact_root / "manifest.tsv"
    data = target.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    with manifest.open("a", encoding="utf-8") as handle:
        handle.write(f"{kind}\t{relative}\t{len(data)}\t{digest}\n")



def _load_plugins(config: ProjectConfig) -> list[LoadedPlugin]:
    plugins: list[LoadedPlugin] = []
    for plugin in config.plugins:
        module = _load_plugin_module(config, plugin.name)
        plugins.append(LoadedPlugin(config=plugin, module=module))
    return plugins



def _load_plugin_module(config: ProjectConfig, name: str) -> ModuleType:
    local_path = _resolve_plugin_path(config, name)
    if local_path is not None:
        return _load_plugin_file(local_path, name)
    try:
        return importlib.import_module(name)
    except ImportError as exc:
        raise CliError(f"插件加载失败 {name}: {exc}") from exc



def _resolve_plugin_path(config: ProjectConfig, name: str) -> Path | None:
    dep_spec = config.deps.get(name)
    candidate_name = dep_spec if dep_spec and (dep_spec.startswith(".") or dep_spec.startswith("/") or dep_spec.endswith(".py")) else name
    path = Path(candidate_name).expanduser()
    if path.is_absolute() or candidate_name.startswith(".") or candidate_name.endswith(".py"):
        candidate = path if path.is_absolute() else config.root / path
        if not candidate.exists():
            raise CliError(f"插件不存在: {candidate.resolve()}")
        return candidate.resolve()
    return None



def _load_plugin_file(path: Path, name: str) -> ModuleType:
    if path.is_dir():
        path = path / "plugin.py"
    if path.suffix != ".py" or not path.exists():
        raise CliError(f"插件必须是 Python 文件: {path}")
    module_name = "ez_plugin_" + re.sub(r"\W+", "_", name)
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise CliError(f"插件加载失败: {path}")
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception as exc:
        raise CliError(f"插件加载失败 {path}: {exc}") from exc
    return module



def _run_plugin_hook(plugins: list[LoadedPlugin], hook_name: str, context: dict[str, Any]):
    for plugin in plugins:
        hook = getattr(plugin.module, hook_name, None)
        if hook is None:
            continue
        if not callable(hook):
            raise CliError(f"插件 {plugin.config.name} 的 {hook_name} 不是可调用对象")
        hook_context = dict(context)
        hook_context.setdefault("stage", hook_name)
        hook_context["plugin"] = plugin.config.name
        hook_context["args"] = list(plugin.config.args)
        try:
            hook(hook_context)
        except Exception as exc:
            raise CliError(f"插件 {plugin.config.name} 执行 {hook_name} 失败: {exc}") from exc


def _run_transformer_hooks(plugins: list[LoadedPlugin], context: dict[str, Any], source: str) -> str:
    transformed = source
    for plugin in plugins:
        hook = getattr(plugin.module, "transform_source", None)
        if hook is None:
            continue
        if not callable(hook):
            raise CliError(f"插件 {plugin.config.name} 的 transform_source 不是可调用对象")
        hook_context = dict(context)
        hook_context["plugin"] = plugin.config.name
        hook_context["args"] = list(plugin.config.args)
        hook_context["stage"] = "transform_source"
        hook_context["source"] = transformed
        try:
            result = hook(hook_context)
        except Exception as exc:
            raise CliError(f"插件 {plugin.config.name} 执行 transform_source 失败: {exc}") from exc
        if result is None:
            continue
        if not isinstance(result, str):
            raise CliError(f"插件 {plugin.config.name} 的 transform_source 必须返回字符串或 None")
        transformed = result
    return transformed



def _compile_project(config: ProjectConfig, compile_target: str, source_plan: list[Path] | None = None,
                     target_arch: str | None = None, ensure_entrypoint: bool = False,
                     plugins: list[LoadedPlugin] | None = None, output: OutputConfig | None = None,
                     build_context: dict[str, Any] | None = None):
    source_plan = source_plan or discover_sources(config)
    base_dir = config.main.parent if config.main is not None else config.root
    return _compile_source_plan(
        config,
        compile_target,
        source_plan,
        base_dir,
        target_arch=target_arch,
        ensure_entrypoint=ensure_entrypoint,
        plugins=plugins,
        output=output,
        build_context=build_context,
    )


def _can_emit_native_object(output: OutputConfig) -> bool:
    return output.os == _native_os() and output.arch == _native_arch() and _load_llvm_binding() is not None


def _can_emit_object(output: OutputConfig) -> bool:
    return _load_llvm_binding() is not None and output.triple != ""


def _module_defines_main(module) -> bool:
    return 'define i32 @"main"' in str(module)


def _extern_search_roots(config: ProjectConfig, compile_target: str, base_dir: Path) -> list[Path]:
    roots: list[Path] = [base_dir, config.root]
    roots.extend(config.extern_search_paths.get("*", []))
    roots.extend(config.extern_search_paths.get(compile_target, []))
    unique: list[Path] = []
    seen: set[Path] = set()
    for root in roots:
        resolved = root.resolve()
        if resolved not in seen:
            seen.add(resolved)
            unique.append(resolved)
    return unique


def _is_system_extern(lib: str) -> bool:
    path = Path(lib)
    return not path.is_absolute() and path.parent == Path(".") and path.suffix == ""


def _resolve_extern_lib(lib, config: ProjectConfig, compile_target: str, base_dir: Path) -> str:
    raw = str(lib[0] if isinstance(lib, tuple) else lib)
    if _is_system_extern(raw):
        return raw
    path = Path(raw).expanduser()
    if path.is_absolute():
        return str(path.resolve())
    matches: list[Path] = []
    for root in _extern_search_roots(config, compile_target, base_dir):
        candidate = (root / path).resolve()
        if candidate.exists():
            matches.append(candidate)
    unique = sorted(dict.fromkeys(matches))
    if len(unique) > 1:
        raise CliError(f"extern 路径存在歧义: {raw} -> {', '.join(str(p) for p in unique)}")
    if len(unique) == 1:
        return str(unique[0])
    return str((base_dir / path).resolve())


def _resolve_extern_libs(libs, config: ProjectConfig, compile_target: str, base_dir: Path) -> list[str]:
    return [_resolve_extern_lib(lib, config, compile_target, base_dir) for lib in libs]


def _resolve_extern_errors(errors: list[str], config: ProjectConfig, compile_target: str, base_dir: Path) -> list[str]:
    """如果 extern 缺失可由 project.toml 搜索路径解析，则消除旧诊断。"""
    resolved_errors: list[str] = []
    pattern = re.compile(r"extern 路径不存在：'([^']+)'")
    for error in errors:
        match = pattern.search(error)
        if match is None:
            resolved_errors.append(error)
            continue
        raw = match.group(1)
        resolved = _resolve_extern_lib(raw, config, compile_target, base_dir)
        if Path(resolved).exists() or _is_system_extern(resolved):
            continue
        resolved_errors.append(error + f"。已搜索: {', '.join(str(p) for p in _extern_search_roots(config, compile_target, base_dir))}")
    return resolved_errors


def _target_triple(arch: str, os_name: str) -> str:
    triple = TARGET_TRIPLES.get((arch, os_name))
    if triple is None:
        raise CliError(f"不支持的目标组合: {os_name}/{arch}")
    return triple


def _apply_target_triple(module, triple: str):
    module.triple = triple


def _emit_object(module, optimize: int, triple: str) -> bytes:
    loaded_llvm = _load_llvm_binding()
    if loaded_llvm is None:
        raise CliError("llvmlite binding 不可用，无法生成对象文件")
    try:
        loaded_llvm.initialize_all_targets()
        loaded_llvm.initialize_all_asmprinters()
        llvm_module = loaded_llvm.parse_assembly(str(module))
        llvm_module.verify()
        target = loaded_llvm.Target.from_triple(triple)
        machine = target.create_target_machine(opt=optimize)
        return machine.emit_object(llvm_module)
    except RuntimeError as exc:
        raise CliError(f"对象文件生成失败: {exc}") from exc


def _emit_object_from_ir(ir_text: str, optimize: int, triple: str) -> bytes:
    loaded_llvm = _load_llvm_binding()
    if loaded_llvm is None:
        raise CliError("llvmlite binding 不可用，无法从 LLVM IR 生成对象文件")
    try:
        loaded_llvm.initialize_all_targets()
        loaded_llvm.initialize_all_asmprinters()
        llvm_module = loaded_llvm.parse_assembly(ir_text)
        llvm_module.verify()
        target = loaded_llvm.Target.from_triple(triple)
        machine = target.create_target_machine(opt=optimize)
        return machine.emit_object(llvm_module)
    except RuntimeError as exc:
        raise CliError(f"LLVM IR 对象文件生成失败: {exc}") from exc


def _link_and_run_bootstrap_ir(ir_file: Path, exe_file: Path, expected_rc: int, work_dir: Path):
    obj_file = ir_file.with_suffix(".o")
    obj_file.write_bytes(_emit_object_from_ir(ir_file.read_text(encoding="utf-8"), 0, _target_triple(_native_arch(), _native_os())))
    _record_build_artifact(work_dir, "object", obj_file)
    _link_executable(obj_file, exe_file, [], work_dir, _native_os())
    _record_build_artifact(work_dir, "executable", exe_file)
    completed = subprocess.run([str(exe_file)], text=True, capture_output=True)
    if completed.stdout:
        print(completed.stdout, end="")
    if completed.stderr:
        print(completed.stderr, end="", file=sys.stderr)
    if completed.returncode != expected_rc:
        raise CliError(f"{exe_file.name} 运行结果不匹配: {completed.returncode} != {expected_rc}")


def _link_executable(obj_file: Path, exe_file: Path, libs: list[str] | None = None, build_dir: Path | None = None, compile_target: str | None = None):
    libs = libs or []
    build_dir = build_dir or obj_file.parent
    link_inputs = [str(obj_file)]
    generated_objects: list[Path] = []
    for lib in libs:
        path = Path(lib)
        if _is_system_extern(lib):
            link_inputs.append(f"-l{lib}")
            continue
        if path.suffix == ".c":
            compiled = _compile_c_extern(path, build_dir, compile_target)
            generated_objects.append(compiled)
            link_inputs.append(str(compiled))
            continue
        if path.suffix == ".framework":
            link_inputs.extend(["-framework", path.stem])
            continue
        if path.suffix == ".js":
            continue
        link_inputs.append(str(path))
    completed = subprocess.run(
        ["cc", *link_inputs, "-o", str(exe_file)],
        text=True,
        capture_output=True,
    )
    if completed.returncode != 0:
        detail = completed.stderr.strip() or completed.stdout.strip()
        raise CliError(f"链接失败: {detail}")


def _link_sdk_artifact(obj_file: Path, output: OutputConfig, libs: list[str], build_dir: Path, name: str) -> Path:
    if output.sdk is None:
        raise CliError(f"{output.os} 目标需要 output.sdk 才能执行 SDK 链接")
    if output.os == "emcc":
        artifact = build_dir / f"{name}.js"
        cmd = [str(_sdk_tool(output.sdk, ["emcc", "upstream/emscripten/emcc"])), str(obj_file), "-o", str(artifact)]
        if _emcc_needs_asyncify(libs):
            cmd.append("-sASYNCIFY")
        for lib in libs:
            path = Path(lib)
            if path.suffix == ".js":
                cmd.extend(["--js-library", str(path)])
            elif _is_system_extern(lib):
                cmd.append(f"-l{lib}")
            else:
                cmd.append(str(path))
        _run_sdk_command(cmd, "emcc SDK 链接失败")
        return artifact

    if output.os == "android":
        artifact = build_dir / f"lib{name}.so"
        clang = _sdk_tool(output.sdk, [
            f"toolchains/llvm/prebuilt/{_ndk_host_tag()}/bin/{output.triple}21-clang",
            f"toolchains/llvm/prebuilt/{_ndk_host_tag()}/bin/clang",
            "bin/clang",
            "clang",
        ])
        link_inputs = _sdk_native_link_inputs(libs, build_dir, output.os, clang)
        if _uses_mobile_ui("android", libs):
            entry = _write_android_jni_entry(build_dir)
            link_inputs.append(str(_compile_c_extern(entry, build_dir, output.os, cc=str(clang))))
        _run_sdk_command([str(clang), "-shared", str(obj_file), *link_inputs, "-o", str(artifact)], "Android SDK 链接失败")
        return artifact

    if output.os == "ios":
        artifact = build_dir / f"lib{name}.dylib"
        clang = _sdk_tool(output.sdk, ["usr/bin/clang", "Toolchains/XcodeDefault.xctoolchain/usr/bin/clang", "bin/clang", "clang"])
        link_inputs = _sdk_native_link_inputs(libs, build_dir, output.os, clang)
        _run_sdk_command([str(clang), "-dynamiclib", str(obj_file), *link_inputs, "-o", str(artifact)], "iOS SDK 链接失败")
        return artifact

    raise CliError(f"{output.os} 目标暂不支持 SDK 链接")


def _emcc_needs_asyncify(libs: list[str]) -> bool:
    """emcc suspend source 与 flow runtime 依赖 Asyncify 恢复执行栈。"""
    async_libs = {
        "packages/std/emcc/runtime.js",
        "packages/std/emcc/time.js",
        "packages/std/emcc/io.js",
        "packages/std/emcc/fs.js",
        "packages/std/emcc/stream.js",
        "packages/std/emcc/process.js",
        "packages/std/emcc/compress.js",
        "packages/std/emcc/net/http.js",
        "packages/std/emcc/net/tcp.js",
        "packages/std/emcc/net/ws.js",
    }
    for lib in libs:
        path = Path(lib).as_posix()
        if any(path.endswith(item) for item in async_libs):
            return True
    return False


def _emit_mobile_ui_bridge(output: OutputConfig, libs: list[str], build_dir: Path, name: str, artifact: Path) -> Path | None:
    """为移动 UI 包生成宿主桥接模板，供平台工程直接接入动态库。"""
    if _uses_mobile_ui("android", libs) and output.os == "android":
        return _emit_android_ui_bridge(build_dir, name, artifact)
    if _uses_mobile_ui("ios", libs) and output.os == "ios":
        return _emit_ios_ui_bridge(build_dir, name, artifact)
    return None


def _uses_mobile_ui(os_name: str, libs: list[str]) -> bool:
    marker = "ez-android-ui" if os_name == "android" else "ez-ios-ui"
    return marker in "\n".join(str(lib) for lib in libs)


def _write_android_jni_entry(build_dir: Path) -> Path:
    source = build_dir / ".ez" / "android_jni_entry.c"
    source.parent.mkdir(parents=True, exist_ok=True)
    source.write_text(
        '// EzLang Android 宿主入口：把 Kotlin Activity 的 native main 转发到 EzLang main。\n'
        '#include <jni.h>\n\n'
        'extern int main(void);\n\n'
        'extern void ezAndroidSetScreenMetrics(int width, int height, float density);\n\n'
        'JNIEXPORT jint JNICALL Java_dev_ezlang_EzLangActivity_main(JNIEnv *env, jclass cls) {\n'
        '    (void)env;\n'
        '    (void)cls;\n'
        '    return (jint)main();\n'
        '}\n'
        'JNIEXPORT void JNICALL Java_dev_ezlang_EzLangActivity_ezAndroidSetScreenMetrics(JNIEnv *env, jclass cls, jint width, jint height, jfloat density) {\n'
        '    (void)env;\n'
        '    (void)cls;\n'
        '    ezAndroidSetScreenMetrics((int)width, (int)height, (float)density);\n'
        '}\n',
        encoding="utf-8",
    )
    return source


def _emit_android_ui_bridge(build_dir: Path, name: str, artifact: Path) -> Path:
    bridge_dir = build_dir / "ez-android-ui-bridge"
    src_dir = bridge_dir / "app" / "src" / "main" / "java" / "dev" / "ezlang"
    src_dir.mkdir(parents=True, exist_ok=True)
    jni_dir = bridge_dir / "app" / "src" / "main" / "jniLibs" / "arm64-v8a"
    jni_dir.mkdir(parents=True, exist_ok=True)
    if artifact.exists():
        shutil.copy2(artifact, jni_dir / artifact.name)
    manifest = bridge_dir / "app" / "src" / "main" / "AndroidManifest.xml"
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text(
        '<manifest xmlns:android="http://schemas.android.com/apk/res/android">\n'
        '  <application android:theme="@style/AppTheme" android:label="EzLang">\n'
        '    <activity android:name=".EzLangActivity" android:exported="true">\n'
        '      <intent-filter>\n'
        '        <action android:name="android.intent.action.MAIN" />\n'
        '        <category android:name="android.intent.category.LAUNCHER" />\n'
        '      </intent-filter>\n'
        '    </activity>\n'
        '  </application>\n'
        '</manifest>\n',
        encoding="utf-8",
    )
    (src_dir / "EzLangActivity.kt").write_text(
        'package dev.ezlang\n\n'
        'import android.app.Activity\n'
        'import android.os.Bundle\n'
        'import android.widget.FrameLayout\n\n'
        'class EzLangActivity : Activity() {\n'
        '    companion object {\n'
        f'        init {{ System.loadLibrary("{artifact.stem.removeprefix("lib")}") }}\n'
        '        @JvmStatic external fun main(): Int\n'
        '        @JvmStatic external fun ezAndroidSetScreenMetrics(width: Int, height: Int, density: Float)\n'
        '    }\n\n'
        '    override fun onCreate(savedInstanceState: Bundle?) {\n'
        '        super.onCreate(savedInstanceState)\n'
        '        val root = FrameLayout(this)\n'
        '        setContentView(root)\n'
        '        val metrics = resources.displayMetrics\n'
        '        ezAndroidSetScreenMetrics(metrics.widthPixels, metrics.heightPixels, metrics.density)\n'
        '        main()\n'
        '    }\n'
        '}\n',
        encoding="utf-8",
    )
    (bridge_dir / "CMakeLists.txt").write_text(
        'cmake_minimum_required(VERSION 3.22)\n'
        f'project({name}_android_bridge)\n'
        '# EzLang 产物由 CLI 生成在同级 dist 目录；Android 工程可把 lib 复制到 jniLibs。\n',
        encoding="utf-8",
    )
    (bridge_dir / "README.md").write_text(
        f'# EzLang Android UI Bridge\n\n动态库: `{artifact.name}`\n\n'
        '把 `app/src/main` 合并到 Android 工程，确保动态库位于 `jniLibs/<abi>/`。\n',
        encoding="utf-8",
    )
    return bridge_dir


def _emit_ios_ui_bridge(build_dir: Path, name: str, artifact: Path) -> Path:
    bridge_dir = build_dir / "ez-ios-ui-bridge"
    sources = bridge_dir / "Sources" / "EzLangBridge"
    sources.mkdir(parents=True, exist_ok=True)
    libs_dir = bridge_dir / "Libraries"
    libs_dir.mkdir(parents=True, exist_ok=True)
    if artifact.exists():
        shutil.copy2(artifact, libs_dir / artifact.name)
    (sources / "EzLangViewController.swift").write_text(
        'import UIKit\n\n'
        '@_silgen_name("main") private func ezlangMain() -> Int32\n\n'
        '@_silgen_name("ezIosSetScreenMetrics") private func ezIosSetScreenMetrics(_ width: Float, _ height: Float, _ scale: Float, _ safeTop: Float, _ safeLeft: Float, _ safeBottom: Float, _ safeRight: Float, _ statusBarHeight: Float)\n\n'
        'public final class EzLangViewController: UIViewController {\n'
        '    public override func viewDidLoad() {\n'
        '        super.viewDidLoad()\n'
        '        view.backgroundColor = .systemBackground\n'
        '        let bounds = UIScreen.main.bounds\n'
        '        let insets = view.safeAreaInsets\n'
        '        ezIosSetScreenMetrics(Float(bounds.width), Float(bounds.height), Float(UIScreen.main.scale), Float(insets.top), Float(insets.left), Float(insets.bottom), Float(insets.right), Float(view.window?.windowScene?.statusBarManager?.statusBarFrame.height ?? 0))\n'
        '        _ = ezlangMain()\n'
        '    }\n'
        '}\n',
        encoding="utf-8",
    )
    (bridge_dir / "Package.swift").write_text(
        '// swift-tools-version: 5.9\n'
        'import PackageDescription\n\n'
        f'let package = Package(name: "{name}IOSBridge", products: [\n'
        '    .library(name: "EzLangBridge", targets: ["EzLangBridge"])\n'
        '], targets: [\n'
        '    .target(name: "EzLangBridge")\n'
        '])\n',
        encoding="utf-8",
    )
    (bridge_dir / "Info.plist").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n'
        '<plist version="1.0"><dict><key>UILaunchStoryboardName</key><string>LaunchScreen</string></dict></plist>\n',
        encoding="utf-8",
    )
    (bridge_dir / "README.md").write_text(
        f'# EzLang iOS UI Bridge\n\n动态库: `{artifact.name}`\n\n'
        '把 `Sources/EzLangBridge` 加入 Xcode 工程，并把动态库加入 Link Binary With Libraries。\n',
        encoding="utf-8",
    )
    return bridge_dir


def _sdk_native_link_inputs(libs: list[str], build_dir: Path, compile_target: str, clang: Path) -> list[str]:
    inputs: list[str] = []
    for lib in libs:
        path = Path(lib)
        if _is_system_extern(lib):
            inputs.append(f"-l{lib}")
        elif path.suffix == ".c":
            inputs.append(str(_compile_c_extern(path, build_dir, compile_target, cc=str(clang))))
        elif path.suffix == ".framework":
            inputs.extend(["-framework", path.stem])
        elif path.suffix == ".js":
            continue
        else:
            inputs.append(str(path))
    return inputs


def _sdk_tool(sdk: Path, candidates: list[str]) -> Path:
    for candidate in candidates:
        path = (sdk / candidate).resolve()
        if path.exists() and path.is_file():
            return path
    joined = ", ".join(candidates)
    raise CliError(f"output.sdk 缺少工具: {joined}")


def _ndk_host_tag() -> str:
    if sys.platform == "darwin":
        return "darwin-x86_64"
    if sys.platform.startswith("linux"):
        return "linux-x86_64"
    if sys.platform.startswith("win"):
        return "windows-x86_64"
    return "linux-x86_64"


def _run_sdk_command(cmd: list[str], label: str):
    completed = subprocess.run(cmd, text=True, capture_output=True)
    if completed.returncode != 0:
        detail = completed.stderr.strip() or completed.stdout.strip()
        raise CliError(f"{label}: {detail}")


def _compile_c_extern(source: Path, build_dir: Path, compile_target: str | None, cc: str = "cc") -> Path:
    if not source.exists():
        raise CliError(f"extern C 源码不存在: {source}")
    extern_dir = build_dir / ".extern"
    extern_dir.mkdir(parents=True, exist_ok=True)
    obj_name = re.sub(r"\W+", "_", str(source.resolve())) + ".o"
    obj_file = extern_dir / obj_name
    cmd = [cc, "-c", str(source), "-o", str(obj_file)]
    if compile_target in {"linux", "macos", "windows", "android", "ios"}:
        cmd.insert(1, f"-DEZ_TARGET_{compile_target.upper()}=1")
    completed = subprocess.run(cmd, text=True, capture_output=True)
    if completed.returncode != 0:
        detail = completed.stderr.strip() or completed.stdout.strip()
        raise CliError(f"extern C 编译失败 {source}: {detail}")
    return obj_file


def _resolve_import(base_dir: Path, import_path: str, config: ProjectConfig) -> Path:
    path = Path(import_path).expanduser()
    if path.is_absolute():
        return path.resolve()
    candidate = (base_dir / path).resolve()
    if candidate.exists():
        return candidate
    if import_path.startswith("std/"):
        std_candidate = (ROOT / "packages" / f"{import_path}.ez").resolve()
        if std_candidate.exists():
            return std_candidate
    package_candidate = _resolve_package_import(import_path, config)
    if package_candidate is not None:
        return package_candidate
    return (config.root / path).resolve()


def _resolve_package_import(import_path: str, config: ProjectConfig) -> Path | None:
    """解析 from "pkg" / from "pkg/sub" 形式的依赖包入口。"""
    if import_path.startswith(".") or import_path.endswith(".ez"):
        return None
    parts = import_path.split("/", 1)
    package_name = parts[0]
    rest = parts[1] if len(parts) > 1 else ""

    roots = _dependency_roots(config, package_name)
    for root in roots:
        entry = _package_entry(root, package_name, rest)
        if entry is not None:
            return entry
    return None


def _dependency_roots(config: ProjectConfig, package_name: str) -> list[Path]:
    roots: list[Path] = []
    bundled_root = ROOT / "packages" / package_name
    if bundled_root.exists():
        roots.append(bundled_root)
    dep_spec = config.deps.get(package_name)
    if dep_spec:
        if dep_spec == "@workspace":
            for member in _expand_workspace_members(config):
                if _workspace_member_name(member) == package_name or member.name == package_name:
                    roots.append(member)
        elif dep_spec.startswith(".") or dep_spec.startswith("/"):
            roots.append(_resolve_path(config.root, dep_spec))
        elif SEMVER_RE.match(dep_spec):
            roots.append(config.root / ".ez" / "deps" / package_name / dep_spec)
            roots.append(_global_dependency_dir(package_name, dep_spec))

    installed_root = config.root / ".ez" / "deps" / package_name
    if installed_root.exists():
        if _package_entry(installed_root, package_name, "") is not None:
            roots.append(installed_root)
        else:
            versions = [p for p in installed_root.iterdir() if p.is_dir()]
            if len(versions) == 1:
                roots.append(versions[0])
    global_installed_root = _ez_home() / "deps" / package_name
    if global_installed_root.exists():
        if _package_entry(global_installed_root, package_name, "") is not None:
            roots.append(global_installed_root)
        else:
            versions = [p for p in global_installed_root.iterdir() if p.is_dir()]
            if len(versions) == 1:
                roots.append(versions[0])
    return sorted(dict.fromkeys(p.resolve() for p in roots))


def _workspace_member_name(member: Path) -> str | None:
    project_file = member / "project.toml"
    if not project_file.exists() or tomllib is None:
        return None
    try:
        with project_file.open("rb") as f:
            data = tomllib.load(f)
    except Exception:
        return None
    project = data.get("project")
    if isinstance(project, dict) and isinstance(project.get("name"), str):
        return project["name"]
    return None


def _package_entry(root: Path, package_name: str, rest: str) -> Path | None:
    root = root.resolve()
    if root.is_file():
        return root if not rest else None
    if not root.exists() or not root.is_dir():
        return None
    if rest:
        sub = root / rest
        candidates = [sub]
        if sub.suffix != ".ez":
            candidates.extend([sub.with_suffix(".ez"), sub / "index.ez", sub / f"{sub.name}.ez"])
        for candidate in candidates:
            if candidate.exists() and candidate.is_file():
                return candidate.resolve()
        return None

    project_file = root / "project.toml"
    if project_file.exists() and tomllib is not None:
        try:
            with project_file.open("rb") as f:
                data = tomllib.load(f)
            main_value = data.get("project", {}).get("main")
            if isinstance(main_value, str):
                candidate = _resolve_path(root, main_value)
                if candidate.exists() and candidate.is_file():
                    return candidate
        except Exception:
            pass

    for candidate in [root / f"{package_name}.ez", root / "index.ez", root / "src" / "index.ez"]:
        if candidate.exists() and candidate.is_file():
            return candidate.resolve()
    return None


def _strip_imports(source: str) -> str:
    return "\n".join(line for line in source.splitlines() if IMPORT_RE.search(line) is None) + "\n"


def _merge_source_plan(config: ProjectConfig, source_plan: list[Path]) -> str:
    if not source_plan:
        return ""
    requested: dict[Path, dict[str, str] | None] = {path.resolve(): {} for path in source_plan[:-1]}
    for importer in source_plan:
        for import_path, specs in _parse_import_decls(importer.read_text(encoding="utf-8")):
            module_path = _resolve_import(importer.parent, import_path, config).resolve()
            module_specs = requested.setdefault(module_path, {})
            if module_specs is not None:
                module_specs.update(specs)

    chunks: list[str] = []
    entry = source_plan[-1].resolve()
    for path in source_plan:
        resolved = path.resolve()
        source = path.read_text(encoding="utf-8")
        if resolved == entry:
            chunks.append(_strip_imports(source))
        else:
            chunks.append(_filter_imported_source(source, requested.get(resolved)))
    return "\n".join(chunks)


def _parse_import_decls(source: str) -> list[tuple[str, dict[str, str]]]:
    imports: list[tuple[str, dict[str, str]]] = []
    for match in IMPORT_DECL_RE.finditer(source):
        specs: dict[str, str] = {}
        for raw_spec in match.group(2).split(','):
            spec = raw_spec.strip()
            if not spec:
                continue
            parts = re.split(r'\s+as\s+', spec, maxsplit=1)
            name = parts[0].strip()
            alias = parts[1].strip() if len(parts) == 2 else name
            if name:
                specs[name] = alias
        imports.append((match.group(1), specs))
    return imports


def _filter_imported_source(source: str, requested: dict[str, str] | None) -> str:
    if requested is None:
        return _strip_imports(source)
    private_chunks: list[str] = []
    exports: dict[str, str] = {}
    for stmt in _top_level_statements(source):
        stripped = stmt.lstrip()
        if not stripped or IMPORT_RE.search(stripped):
            continue
        export_name = _exported_decl_name(stripped)
        if export_name is not None:
            exports[export_name] = stmt
            continue
        private_chunks.append(stmt)

    selected = {name for name in requested if name in exports}
    changed = True
    while changed:
        changed = False
        selected_text = "\n".join(exports[name] for name in selected)
        for name in exports:
            if name in selected:
                continue
            if re.search(rf'\b{re.escape(name)}\b', selected_text):
                selected.add(name)
                changed = True

    chunks = private_chunks + [
        _rename_exported_decl(exports[name], name, requested.get(name, name)) if name in requested else exports[name]
        for name in exports
        if name in selected
    ]
    return "\n".join(chunks) + "\n"


def _top_level_statements(source: str) -> list[str]:
    statements: list[str] = []
    start = 0
    brace_depth = 0
    paren_depth = 0
    bracket_depth = 0
    in_line_comment = False
    in_block_comment = False
    in_string = False
    escape = False
    index = 0
    length = len(source)

    while index < length:
        char = source[index]
        nxt = source[index + 1] if index + 1 < length else ""
        if in_line_comment:
            if char == "\n":
                in_line_comment = False
            index += 1
            continue
        if in_block_comment:
            if char == "*" and nxt == "/":
                in_block_comment = False
                index += 2
            else:
                index += 1
            continue
        if in_string:
            if escape:
                escape = False
            elif char == "\\":
                escape = True
            elif char == '"':
                in_string = False
            index += 1
            continue
        if char == "/" and nxt == "/":
            in_line_comment = True
            index += 2
            continue
        if char == "/" and nxt == "*":
            in_block_comment = True
            index += 2
            continue
        if char == '"':
            in_string = True
        elif char == "{":
            brace_depth += 1
        elif char == "}":
            brace_depth = max(0, brace_depth - 1)
            if brace_depth == 0 and paren_depth == 0 and bracket_depth == 0:
                end = index + 1
                while end < length and source[end] in " \t\r\n;":
                    end += 1
                statements.append(source[start:end].strip())
                start = end
                index = end
                continue
        elif char == "(":
            paren_depth += 1
        elif char == ")":
            paren_depth = max(0, paren_depth - 1)
        elif char == "[":
            bracket_depth += 1
        elif char == "]":
            bracket_depth = max(0, bracket_depth - 1)
        elif char == ";" and brace_depth == 0 and paren_depth == 0 and bracket_depth == 0:
            end = index + 1
            statements.append(source[start:end].strip())
            start = end
        index += 1
    tail = source[start:].strip()
    if tail:
        statements.append(tail)
    return statements


def _exported_decl_name(stmt: str) -> str | None:
    text = _strip_leading_comments(stmt).strip()
    if not text.startswith("export"):
        return None
    rest = text[len("export"):].lstrip()
    match = re.match(r'(?:declare\s+)?(?:const|let|static)\s+([A-Za-z_][A-Za-z0-9_]*)\b', rest)
    if match:
        return match.group(1)
    match = re.match(r'struct\s+([A-Z][A-Za-z0-9_]*)\b', rest)
    if match:
        return match.group(1)
    match = re.match(r'type\s+([A-Z][A-Za-z0-9_]*)\b', rest)
    if match:
        return match.group(1)
    return None


def _rename_exported_decl(stmt: str, name: str, alias: str) -> str:
    if not alias or alias == name:
        return stmt
    offset = stmt.find("export")
    if offset < 0:
        return stmt
    head = stmt[:offset]
    body = stmt[offset:]
    body = re.sub(
        rf'\b((?:export\s+)?(?:declare\s+)?(?:const|let|static)\s+){re.escape(name)}\b',
        rf'\1{alias}',
        body,
        count=1,
    )
    body = re.sub(
        rf'\b((?:export\s+)?struct\s+){re.escape(name)}\b',
        rf'\1{alias}',
        body,
        count=1,
    )
    body = re.sub(
        rf'\b((?:export\s+)?type\s+){re.escape(name)}\b',
        rf'\1{alias}',
        body,
        count=1,
    )
    return head + body


def _strip_leading_comments(text: str) -> str:
    while True:
        stripped = text.lstrip()
        if stripped.startswith("//"):
            newline = stripped.find("\n")
            if newline < 0:
                return ""
            text = stripped[newline + 1:]
            continue
        if stripped.startswith("/*"):
            end = stripped.find("*/", 2)
            if end < 0:
                return ""
            text = stripped[end + 2:]
            continue
        return stripped


def _format_sources(config: ProjectConfig, sources: list[Path]) -> str:
    return ", ".join(str(path.relative_to(config.root)) if path.is_relative_to(config.root) else str(path) for path in sources)


def _collect_fmt_files(config: ProjectConfig, paths: list[str]) -> list[Path]:
    roots = [_resolve_path(Path.cwd(), p) for p in paths] if paths else [Path.cwd()]
    files: list[Path] = []
    for root in roots:
        if root is None:
            continue
        if root.is_dir():
            files.extend(_iter_fmt_files(root))
        elif root.is_file() and root.suffix == ".ez":
            files.append(root)
        else:
            raise CliError(f"fmt 只支持 .ez 文件或目录: {root}")
    return sorted(dict.fromkeys(path.resolve() for path in files))


_FMT_SKIP_DIRS = {".ez", ".git", ".venv", "venv", "node_modules", "dist", "out", "__pycache__"}


def _iter_fmt_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for current, dirnames, filenames in os.walk(root):
        dirnames[:] = [name for name in dirnames if name not in _FMT_SKIP_DIRS]
        current_path = Path(current)
        for filename in filenames:
            if filename.endswith(".ez"):
                files.append(current_path / filename)
    return sorted(files)


def _collect_test_files(config: ProjectConfig, paths: list[str]) -> list[Path]:
    roots = [_resolve_path(Path.cwd(), p) for p in paths]
    if not roots:
        tests_dir = config.root / "tests"
        roots = [tests_dir] if tests_dir.exists() else ([config.main] if config.main else [])
    files: list[Path] = []
    for root in roots:
        if root is None:
            continue
        if root.is_dir():
            files.extend(sorted(root.rglob("*.ez")))
        elif root.suffix == ".ez":
            files.append(root)
        else:
            raise CliError(f"test 只支持 .ez 文件或目录: {root}")
    return sorted(dict.fromkeys(path.resolve() for path in files))


def _count_test_symbols(source: str) -> int:
    names = set(re.findall(r'\b(?:const|let)\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*\(', source))
    names.update(re.findall(r'\bfn\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(', source))
    return sum(1 for name in names if name.startswith("test") or name.endswith("_test"))


def _test_registration_locations(source: str) -> dict[str, int]:
    locations: dict[str, int] = {}
    register_re = re.compile(r'\btestRegister\s*\([^)]*\bname\s*=\s*"([^"]+)"')
    param_re = re.compile(r'\btestRegisterParam\s*\([^)]*\bname\s*=\s*"([^"]+)"[^)]*\bparam\s*=\s*"([^"]+)"')
    for line_no, line in enumerate(source.splitlines(), start=1):
        for match in register_re.finditer(line):
            locations.setdefault(match.group(1), line_no)
        for match in param_re.finditer(line):
            locations.setdefault(f"{match.group(1)}[{match.group(2)}]", line_no)
    return locations


def _annotate_test_failure_detail(detail: str, test_file: Path, locations: dict[str, int], root: Path) -> str:
    if not detail or not locations:
        return detail
    display = test_file.relative_to(root) if test_file.is_relative_to(root) else test_file

    def repl(match: re.Match) -> str:
        name = match.group(1)
        line = locations.get(name)
        if line is None:
            return match.group(0)
        return f"test failed: {display}:{line} {name}:"

    return re.sub(r'test failed:\s+([^:\n]+):', repl, detail, count=1)



def _format_ez_source(source: str) -> str:
    raw_lines = source.splitlines()
    formatted: list[str] = []
    indent = 0
    index = 0
    in_block_comment = False
    while index < len(raw_lines):
        line = raw_lines[index]
        stripped = line.strip()
        if not stripped:
            formatted.append("")
            index += 1
            continue

        if in_block_comment:
            formatted.append("    " * indent + stripped)
            if "*/" in stripped:
                in_block_comment = False
            index += 1
            continue

        if stripped.startswith("/*"):
            formatted.append("    " * indent + stripped)
            in_block_comment = "*/" not in stripped
            index += 1
            continue

        if stripped.startswith("//"):
            comment, code = _split_comment_code_line(stripped)
            formatted.append("    " * indent + comment)
            if not code:
                index += 1
                continue
            stripped = code

        if _starts_multiline_import(stripped):
            import_lines = [stripped]
            index += 1
            while index < len(raw_lines):
                import_lines.append(raw_lines[index].strip())
                if "}" in raw_lines[index]:
                    break
                index += 1
            formatted.append("    " * indent + _format_import_lines(import_lines))
            index += 1
            continue

        leading_closes = _leading_format_closes(stripped)
        if leading_closes:
            indent = max(indent - leading_closes, 0)
        if stripped.startswith("}"):
            indent = max(indent - 1, 0)
        formatted_line = _format_ez_line(stripped)
        formatted.append("    " * indent + formatted_line)
        indent += _format_line_indent_delta(formatted_line)
        index += 1
    while formatted and formatted[-1] == "":
        formatted.pop()
    return "\n".join(line.rstrip() for line in formatted) + "\n"


def _split_comment_code_line(line: str) -> tuple[str, str]:
    code_match = re.search(
        r"\s((?:export\s+)?(?:from\s+\"|extern\s+\"|declare\b|struct\b|type\b|let\b|const\b|static\b))",
        line[2:],
    )
    if code_match is None:
        return line, ""
    start = 2 + code_match.start(1)
    return line[:start].rstrip(), line[start:].strip()


def _starts_multiline_import(line: str) -> bool:
    return bool(re.match(r'from\s+"[^"]+"\s+import\s*\{\s*$', line))


def _format_import_lines(lines: list[str]) -> str:
    text = " ".join(line.strip() for line in lines)
    match = re.match(r'from\s+("[^"]+")\s+import\s*\{(.*?)\}\s*;?$', text)
    if match is None:
        return _format_ez_line(text)
    names = [name.strip() for name in match.group(2).split(",") if name.strip()]
    return f"from {match.group(1)} import {{ {', '.join(names)} }};"


def _format_ez_line(line: str) -> str:
    trailing_comment = ""
    code = line
    comment_index = _line_comment_index(line)
    if comment_index is not None:
        code = line[:comment_index].rstrip()
        trailing_comment = " " + line[comment_index:].strip()
    code = _normalize_ez_code_spacing(code.strip())
    return (code + trailing_comment).rstrip()


def _leading_format_closes(line: str) -> int:
    count = 0
    for ch in line:
        if ch in ")]":
            return 1
            continue
        break
    return count


def _format_line_indent_delta(line: str) -> int:
    code = line
    comment_index = _line_comment_index(line)
    if comment_index is not None:
        code = line[:comment_index]
    opens = 0
    closes = 0
    in_string = False
    escape = False
    for ch in code:
        if in_string:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_string = False
            continue
        if ch == '"':
            in_string = True
            continue
        if ch in "{[(":
            opens += 1
        elif ch in "}])":
            closes += 1
    return 1 if opens > closes else 0


def _line_comment_index(line: str) -> int | None:
    in_string = False
    escape = False
    for index in range(len(line) - 1):
        ch = line[index]
        if in_string:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_string = False
            continue
        if ch == '"':
            in_string = True
            continue
        if line[index:index + 2] == "//":
            return index
    return None


def _normalize_ez_code_spacing(code: str) -> str:
    if not code:
        return code
    code, strings = _protect_format_strings(code)
    code, compound_ops = _protect_format_compound_ops(code)
    code = re.sub(r"\s+", " ", code)
    code = re.sub(r"\s*\.\s*", ".", code)
    code = re.sub(r"\s*,\s*", ", ", code)
    code = re.sub(r"\s*;\s*$", ";", code)
    code = re.sub(r"\(\s+", "(", code)
    code = re.sub(r"\s+\)", ")", code)
    code = re.sub(r"\[\s+", "[", code)
    code = re.sub(r"\s+\]", "]", code)
    code = re.sub(r"(?<=[A-Za-z0-9_>\])])\s*\{", " {", code)
    code = re.sub(r"\{\s+", "{ ", code)
    code = re.sub(r"\s+\}", " }", code)
    code = re.sub(r"\s*(==|!=|<=|>=|&&|\|\||=>|->|=)\s*", r" \1 ", code)
    code = re.sub(r"\s*([+\-*/%])\s*", r" \1 ", code)
    code = _compact_unary_minus(code)
    code = re.sub(r"\s*:\s*", ": ", code)
    code = re.sub(r"(?<=\s)\?\s*([^:;]+?):\s*", r"? \1 : ", code)
    code = re.sub(r"\s*\?\s*(?=[,);])", "?", code)
    code = re.sub(r"\b([A-Za-z_][A-Za-z0-9_]*|\$[A-Za-z0-9_]+)\s*<\s*([^<>\n]+?)\s*>\s*(?=\()", _compact_generic_match, code)
    code = re.sub(r"\b(List|Dict|Vec)\s*<\s*([^<>\n]+?)\s*>", _compact_generic_match, code)
    code = re.sub(r"\s+", " ", code).strip()
    code = re.sub(r"\( ", "(", code)
    code = re.sub(r" \)", ")", code)
    code = re.sub(r"\[ ", "[", code)
    code = re.sub(r" \]", "]", code)
    code = _restore_format_compound_ops(code, compound_ops)
    return _restore_format_strings(code, strings)


def _protect_format_strings(code: str) -> tuple[str, list[str]]:
    strings: list[str] = []

    def repl(match: re.Match) -> str:
        strings.append(match.group(0))
        return f"__EZ_FMT_STRING_{len(strings) - 1}__"

    return re.sub(r'"(?:[^"\\\r\n]|\\.)*"', repl, code), strings


def _restore_format_strings(code: str, strings: list[str]) -> str:
    for index, value in enumerate(strings):
        code = code.replace(f"__EZ_FMT_STRING_{index}__", value)
    return code


def _protect_format_compound_ops(code: str) -> tuple[str, list[str]]:
    operators: list[str] = []

    def repl(match: re.Match) -> str:
        operators.append(match.group(0))
        return f"__EZ_FMT_OP_{len(operators) - 1}__"

    return re.sub(r"\+=|-=|\*=|/=|%=|&=|\|=|\^=|<<=|>>=", repl, code), operators


def _restore_format_compound_ops(code: str, operators: list[str]) -> str:
    for index, value in enumerate(operators):
        code = code.replace(f"__EZ_FMT_OP_{index}__", value)
    return code


def _compact_unary_minus(code: str) -> str:
    unary_prefix = r"(^|(?:[=(\[{,:?]|=>|return|throw)\s+)"
    return re.sub(rf"{unary_prefix}-\s+([A-Za-z_$0-9])", r"\1-\2", code)


def _compact_generic_match(match: re.Match) -> str:
    inner = re.sub(r"\s*,\s*", ", ", match.group(2).strip())
    return f"{match.group(1)}<{inner}>"



def _tokenize_format_source(source: str) -> list[str]:
    pattern = re.compile(
        r'"(?:[^"\\\r\n]|\\.)*"|//[^\n]*|/\*.*?\*/|\.\.\.|==|!=|<=|>=|<<=|>>=|&&|\|\||\+=|-=|\*=|/=|%=|&=|\|=|\^=|<<|>>|=>|->|(?:[A-Za-z_][A-Za-z0-9_]*|\$[A-Za-z0-9_]+)|\d+(?:\.\d+)?(?:[eE][+-]?\d+)?|0x[0-9A-Fa-f_]+|0b[01_]+|0o[0-7_]+|.',
        re.DOTALL,
    )
    tokens: list[str] = []
    for match in pattern.finditer(source):
        token = match.group(0)
        if token.isspace():
            continue
        tokens.append(token)
    return tokens



def _append_token(current: str, token: str) -> str:
    if not current:
        return token
    if token in {",", ";", ")", "]", "}"}:
        return current.rstrip() + token
    if token == "(":
        stripped = current.rstrip()
        if re.search(r"(?:=|=>|\?|\bin|\breturn|\bthrow)$", stripped):
            return stripped + " " + token
        return stripped + token
    if token == "[":
        return current.rstrip() + token
    if token == ":":
        return current.rstrip() + ": "
    if token == ".":
        return current.rstrip() + "."
    if current.endswith(": ") or current.endswith("."):
        return current + token
    return current.rstrip() + " " + token


def _create_release_package(config: ProjectConfig) -> bytes:
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.write(config.path, "project.toml")
        for source in _collect_release_sources(config):
            archive.write(source, source.relative_to(config.root).as_posix())
    return buffer.getvalue()



def _collect_release_sources(config: ProjectConfig) -> list[Path]:
    sources: set[Path] = set()
    if config.main is not None:
        sources.update(discover_sources(config))
    for path in config.root.rglob("*.ez"):
        if ".ez" in path.relative_to(config.root).parts:
            continue
        sources.add(path.resolve())
    return sorted(sources)



def _publish_release_package(config: ProjectConfig, package_name: str, package_data: bytes) -> str:
    if _is_http_url(config.registry or ""):
        url = config.registry.rstrip("/") + f"/{config.name}/{config.version}/{package_name}"
        request = urllib.request.Request(url, data=package_data, method="PUT", headers={"Content-Type": "application/zip"})
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                response.read()
        except (urllib.error.URLError, TimeoutError) as exc:
            raise CliError(f"release 上传失败 {url}: {exc}") from exc
        return url
    release_dir = _resolve_path(config.root, config.registry or "") / config.name / config.version
    release_dir.mkdir(parents=True, exist_ok=True)
    package_path = release_dir / package_name
    package_path.write_bytes(package_data)
    return str(package_path)



def _install_remote_dependency(config: ProjectConfig, name: str, version: str, *, global_install: bool = False) -> Path:
    if not config.registry:
        raise CliError(f"远端依赖 {name} 需要 [project].registry")
    install_dir = _global_dependency_dir(name, version) if global_install else config.root / ".ez" / "deps" / name / version
    if _is_http_url(config.registry):
        _download_remote_package(config.registry, name, version, install_dir)
    else:
        source_dir = _resolve_path(config.root, config.registry) / name / version
        if not source_dir.exists():
            raise CliError(f"远端依赖不存在: {source_dir}")
        package_zip = source_dir / f"{name}-{version}.zip"
        if package_zip.exists():
            _extract_package_zip(package_zip.read_bytes(), install_dir)
        else:
            _copy_package_dir(source_dir, install_dir)
    return install_dir



def _ez_home() -> Path:
    return Path(os.environ.get("EZLANG_HOME", "~/.ez")).expanduser().resolve()



def _global_dependency_dir(name: str, version: str) -> Path:
    return _ez_home() / "deps" / name / version



def _download_remote_package(registry: str, name: str, version: str, install_dir: Path):
    zip_url = registry.rstrip("/") + f"/{name}/{version}/{name}-{version}.zip"
    legacy_url = registry.rstrip("/") + f"/{name}/{version}/{name}.ez"
    try:
        with urllib.request.urlopen(zip_url, timeout=30) as response:
            package_data = response.read()
        _extract_package_zip(package_data, install_dir)
        return
    except (urllib.error.URLError, TimeoutError) as zip_exc:
        try:
            with urllib.request.urlopen(legacy_url, timeout=30) as response:
                source_data = response.read()
        except (urllib.error.URLError, TimeoutError) as legacy_exc:
            raise CliError(f"远端依赖下载失败 {zip_url} 或 {legacy_url}: {legacy_exc}") from zip_exc

    if install_dir.exists():
        shutil.rmtree(install_dir)
    install_dir.mkdir(parents=True, exist_ok=True)
    (install_dir / f"{name}.ez").write_bytes(source_data)



def _copy_package_dir(source_dir: Path, install_dir: Path):
    if install_dir.exists():
        shutil.rmtree(install_dir)
    shutil.copytree(source_dir, install_dir)



def _extract_package_zip(package_data: bytes, install_dir: Path):
    if install_dir.exists():
        shutil.rmtree(install_dir)
    install_dir.mkdir(parents=True, exist_ok=True)
    try:
        with zipfile.ZipFile(BytesIO(package_data)) as archive:
            for member in archive.infolist():
                if member.is_dir():
                    continue
                member_path = PurePosixPath(member.filename)
                if (
                    member_path.is_absolute()
                    or ".." in member_path.parts
                    or "\\" in member.filename
                    or re.match(r"^[A-Za-z]:", member.filename)
                ):
                    raise CliError(f"远端依赖包包含非法路径: {member.filename}")
                target = install_dir / Path(*member_path.parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(member) as source:
                    target.write_bytes(source.read())
    except zipfile.BadZipFile as exc:
        raise CliError("远端依赖包不是有效 zip 文件") from exc



def _is_http_url(value: str) -> bool:
    return value.startswith("http://") or value.startswith("https://")



def _expand_workspace_members(config: ProjectConfig) -> list[Path]:
    members: list[Path] = []
    for pattern in config.workspace_members:
        matches = glob.glob(str(config.root / pattern))
        members.extend(Path(match).resolve() for match in matches)
    return sorted(members)


def _select_run_output(config: ProjectConfig) -> OutputConfig:
    native = _native_os()
    native_arch = _native_arch()
    for output in config.outputs:
        if output.os == native and output.arch == native_arch:
            return output
    for output in config.outputs:
        if output.os == native:
            return output
    return config.outputs[0]


def _select_test_output(config: ProjectConfig) -> OutputConfig:
    return _select_run_output(config)


def _required_str(mapping: dict[str, Any], key: str, label: str) -> str:
    value = mapping.get(key)
    if not isinstance(value, str) or not value:
        raise CliError(f"缺少 {label}")
    return value


def _validate_semver(value: str, label: str):
    if not SEMVER_RE.match(value):
        raise CliError(f"{label} 版本号无效: {value}")


def _resolve_path(root: Path, value: str) -> Path:
    path = Path(value).expanduser()
    if path.is_absolute():
        return path.resolve()
    return (root / path).resolve()


def _format_libs(libs) -> str:
    return ", ".join(str(lib[0] if isinstance(lib, tuple) else lib) for lib in libs)


def _native_os() -> str:
    name = platform.system().lower()
    if name == "darwin":
        return "macos"
    if name.startswith("win"):
        return "windows"
    return "linux"


def _native_arch() -> str:
    machine = platform.machine().lower()
    if machine in {"arm64", "aarch64"}:
        return "aarch64"
    return "x86_64"


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
