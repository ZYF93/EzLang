# EzLang CLI 使用手册

[English](en/cli-manual.md)

EzLang CLI 入口位于 [cli/ez.py](../cli/ez.py)。在仓库根目录执行 `pip install -e .` 后会注册本地命令 `ez`。常用命令如下。

本篇聚焦命令行为和参数速查；`project.toml` 字段、目标平台和 VS Code/LSP 配置的完整说明见 [工具链与项目配置指南](toolchain.md)。

## 查看帮助

```bash
ez --help
ez build --help
```

## 初始化

```bash
ez init path/to/app --name app
ez init path/to/app --template https://example.com/template.git
```

不指定模板时会创建 `project.toml` 和 `src/main.ez`；指定 `--template` 时会浅克隆模板仓库并复制其内容。

## 项目配置

默认读取 `project.toml`：

```toml
[project]
name = "demo"
version = "0.1.0"
# main 可省略；省略时自动查找 src/main.ez、src/index.ez、main.ez 或 index.ez
main = "src/index.ez"
optimize = 2
public = true
registry = "local"

[[output]]
arch = "x86_64"
os = "linux"
dir = "dist/linux"
```

支持的 `os` 包括：

- `linux`
- `macos`
- `windows`
- `android`
- `ios`
- `emcc`
- `freestanding`

支持的 `arch` 包括：

- `x86_64`
- `aarch64`
- `arm`
- `wasm32`
- `riscv64`

## 构建

```bash
ez build --project project.toml
```

构建流程：

1. 读取 `project.toml`。
2. 根据 import 发现源文件依赖图。
3. 运行语义分析。
4. 生成 LLVM IR。
5. 写出 `.ll`。
6. 可用时写出 `.o`。
7. 本机目标存在 `main` 时链接同名可执行文件；配置 `output.sdk` 的 `emcc` / `android` / `ios` 目标会调用对应 SDK 生成平台产物。

## 运行

```bash
ez run --project project.toml
ez run path/to/file.ez
```

未传文件时，`run` 优先读取 `project.toml` 的 `[project].main`；未配置时自动查找 `src/main.ez`、`src/index.ez`、`main.ez` 或 `index.ez`。传入 `.ez` 文件时，CLI 会直接把该文件作为入口运行；若当前目录存在 `project.toml`，会复用项目依赖、extern 和优化配置，并把输出写到 `.ez/run/<文件名>/`。`run` 只支持本机可执行产物，项目模式下会优先选择本机 `os` + `arch` 输出目标。

## 测试

```bash
ez test --project project.toml
ez test --project project.toml tests/foo.ez
```

未指定路径时，`test` 默认查找 `tests/` 下的 `.ez` 文件；没有 `tests/` 时回退到项目入口文件。

## 安装依赖

```bash
ez install --project project.toml
ez install -g --project project.toml
```

支持：

- 本地路径依赖
- workspace 依赖
- 远端 registry 版本依赖。`install` 优先下载 `name-version.zip`（即 `ez release` 产物），并兼容旧的单文件 `name.ez` 包。

`-g` / `--global` 只安装版本依赖，目标目录为 `$EZLANG_HOME/deps/<name>/<version>`；未设置 `EZLANG_HOME` 时使用 `~/.ez/deps/<name>/<version>`。项目导入版本依赖时会同时查找项目本地 `.ez/deps` 和全局缓存。

## 格式化

```bash
ez fmt --project project.toml src/index.ez
ez fmt --project project.toml --check src/index.ez
```

传入文件或目录时只处理指定路径；未传路径时递归格式化执行命令所在目录下的 `.ez` 文件。`--check` / `--dry-run` 只检查，不写回。

## 自举检查

```bash
ez bootstrap-status
ez bootstrap-check
ez bootstrap-check --quick
```

`bootstrap-status` 输出自举路线中关键源码、文档与运行时边界的存在状态。`bootstrap-check` 执行完整自举 smoke：用宿主 stage0 构建 Ez 版 stage1 编译器，继续生成并验证后续 stage 产物、重复编译 manifest 与构建产物 manifest。`--quick` 只运行 stage1 快速门禁：构建 stage1、运行 stage1 smoke、编译少量核心样例与 `compiler-ez/index.ez`，并写出 `stage1-manifest.txt`、`stage1-repeat-manifest.txt` 和 `stage1-artifacts-manifest.tsv`，适合在开发中快速确认自举链前半段没有断裂。

## 发布

```bash
ez release --project project.toml
ez release --project project.toml --dry-run
```

发布会校验版本号、`public` 配置，并打包源码上传到 registry 或本地目录。
发布包文件名为 `<name>-<version>.zip`，可被 `ez install` 作为版本依赖安装。
本地 registry 写入 `<registry>/<name>/<version>/<name>-<version>.zip`；HTTP(S) registry 使用 `PUT <registry>/<name>/<version>/<name>-<version>.zip` 上传，Content-Type 为 `application/zip`。`--dry-run` 只校验，不写文件或上传。

## 插件 hook

`project.toml` 可配置插件：

```toml
[[plugins]]
name = "./plugin.py"
args = ["release=true"]
```

插件是 Python 构建 hook。当前插件不替换编译器前端或后端；插件可以在编译前转换合并后的源码，也可以在任意 hook 中通过 `context["emit"]` 创建构建辅助产物。`emit` 是 hook context 上的产物创建能力，不是独立的 emitter 阶段；核心语义分析和内置 LLVM/object/link 流程仍由宿主编译器执行。插件模块可实现：

- `before_build(context)`
- `transform_source(context)`：接收 `context["source"]`，返回新的源码字符串或 `None`
- `after_analyze(context)`
- `after_build(context)`

`context` 包含 `project`、`version`、`description`、`root`、`project_file`、`main`、`optimize`、`output`、`sources`、`emit`；`emit(name="path", content="...")` 或 `emit(name="path", data=b"...")` 会把产物写入当前输出目录的 `.ez-artifacts/` 下并返回产物路径。`emit` 支持 `kind="text" | "ir" | "object" | "executable" | "sdk"`，默认是 `text`。插件创建的产物和内置构建生成的 IR、object、executable、SDK 产物都会追加记录到 `.ez-artifacts/manifest.tsv`，每行格式为 `kind<TAB>path<TAB>size<TAB>sha256`。`transform_source` 额外包含 `source`；`after_analyze` 额外包含 `analysis_error_count`、`source_count`；`after_build` 还包含 `ir`、`object`、`executable`、`sdk_artifact`、`extern_libs`。每次 hook 调用时都会附加当前 `stage`、`plugin` 与该插件的 `args`。
