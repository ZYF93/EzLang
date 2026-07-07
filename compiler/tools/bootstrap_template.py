"""自举模板字符串的提取与回写工具。"""

from __future__ import annotations

import re
from pathlib import Path

TEMPLATE_DECL = 'export const mainCliArgsTemplate: Str = "'
STAGE3_COMPILER_RE = re.compile(r'@\.stage3\.compiler\.ir = private unnamed_addr constant \[(\d+) x i8\] c"(.*?)"', re.S)


def decode_ez_string(raw: str) -> str:
    chars: list[str] = []
    index = 0
    while index < len(raw):
        char = raw[index]
        if char != "\\":
            chars.append(char)
            index += 1
            continue
        if index + 1 >= len(raw):
            raise ValueError("字符串以未完成的转义结尾")
        escaped = raw[index + 1]
        if escaped == "n":
            chars.append("\n")
            index += 2
        elif escaped == '"':
            chars.append('"')
            index += 2
        elif escaped == "\\":
            chars.append("\\")
            index += 2
        elif raw[index + 1 : index + 3] == "00":
            chars.append("\x00")
            index += 3
        else:
            raise ValueError(f"未知 Ez 字符串转义: {raw[index:index + 10]!r}")
    return "".join(chars)


def encode_ez_string(value: str) -> str:
    chars: list[str] = []
    for char in value:
        if char == "\n":
            chars.append("\\n")
        elif char == '"':
            chars.append('\\"')
        elif char == "\\":
            chars.append("\\\\")
        elif char == "\x00":
            chars.append("\\00")
        else:
            chars.append(char)
    return "".join(chars)


def extract_main_cli_template_source(emitter_text: str) -> tuple[str, int, int]:
    start = emitter_text.index(TEMPLATE_DECL) + len(TEMPLATE_DECL)
    end = emitter_text.index('";\n', start)
    return emitter_text[start:end], start, end


def decode_main_cli_template(emitter_text: str) -> str:
    raw, _, _ = extract_main_cli_template_source(emitter_text)
    return decode_ez_string(raw)


def replace_main_cli_template(emitter_text: str, ir_text: str) -> str:
    _, start, end = extract_main_cli_template_source(emitter_text)
    return emitter_text[:start] + encode_ez_string(ir_text) + emitter_text[end:]


def render_emitter_from_template(emitter_text: str, template_text: str) -> str:
    return replace_main_cli_template(emitter_text, template_text)


def templates_are_synced(emitter_text: str, template_text: str) -> bool:
    return decode_main_cli_template(emitter_text) == template_text


def llvm_c_string_length(body: str) -> int:
    index = 0
    length = 0
    while index < len(body):
        if body[index] == "\\" and index + 2 < len(body):
            maybe_hex = body[index + 1 : index + 3]
            try:
                int(maybe_hex, 16)
            except ValueError:
                index += 1
            else:
                index += 3
                length += 1
                continue
        index += 1
        length += 1
    return length


def decode_llvm_c_string(body: str) -> str:
    chars: list[str] = []
    index = 0
    while index < len(body):
        if body[index] == "\\" and index + 2 < len(body):
            maybe_hex = body[index + 1 : index + 3]
            try:
                value = int(maybe_hex, 16)
            except ValueError:
                chars.append(body[index])
                index += 1
            else:
                chars.append(chr(value))
                index += 3
        else:
            chars.append(body[index])
            index += 1
    return "".join(chars)


def encode_llvm_c_string(value: str) -> str:
    chars: list[str] = []
    for char in value:
        code = ord(char)
        if char == "\n":
            chars.append("\\0A")
        elif char == '"':
            chars.append("\\22")
        elif char == "\\":
            chars.append("\\5C")
        elif code == 0:
            chars.append("\\00")
        elif code < 32 or code >= 127:
            chars.append(f"\\{code:02X}")
        else:
            chars.append(char)
    return "".join(chars)


def _stage3_compiler_match(ir_text: str) -> re.Match[str]:
    match = STAGE3_COMPILER_RE.search(ir_text)
    if match is None:
        raise ValueError("找不到 @.stage3.compiler.ir 常量")
    return match


def decode_stage3_compiler_ir(ir_text: str) -> str:
    body = _stage3_compiler_match(ir_text).group(2)
    decoded = decode_llvm_c_string(body)
    return decoded[:-1] if decoded.endswith("\x00") else decoded


def replace_stage3_compiler_ir(ir_text: str, stage3_ir: str) -> str:
    match = _stage3_compiler_match(ir_text)
    body = encode_llvm_c_string(stage3_ir + "\x00")
    length = llvm_c_string_length(body)
    replacement = f'@.stage3.compiler.ir = private unnamed_addr constant [{length} x i8] c"{body}"'
    old_length = int(match.group(1))
    updated = ir_text[: match.start()] + replacement + ir_text[match.end() :]
    updated = updated.replace(
        f"getelementptr inbounds [{old_length} x i8], [{old_length} x i8]* @.stage3.compiler.ir",
        f"getelementptr inbounds [{length} x i8], [{length} x i8]* @.stage3.compiler.ir",
    )
    return updated


def stage3_compiler_ir_declared_length(ir_text: str) -> int:
    return int(_stage3_compiler_match(ir_text).group(1))


def stage3_compiler_ir_actual_length(ir_text: str) -> int:
    return llvm_c_string_length(_stage3_compiler_match(ir_text).group(2))


def read_main_cli_template(path: Path) -> str:
    return decode_main_cli_template(path.read_text(encoding="utf-8"))


def read_template_source(path: Path) -> str:
    return path.read_text(encoding="utf-8")
