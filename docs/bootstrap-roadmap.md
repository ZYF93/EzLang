# EzLang 完全自举路线图

## 目标

完全自举的判定标准是：EzLang 编译器主体由 EzLang 编写，并且可以用上一代 EzLang 编译器构建下一代 EzLang 编译器，生成的下一代编译器再构建自身得到可比对的稳定产物。

## 当前能力基线

- **前端**：ANTLR4 文法位于 `grammar/EzLang.g4`，Python 解析器生成物位于 `compiler/src/parser/`。
- **语义分析**：符号表、类型检查、模块导入、extern/declare 诊断位于 `compiler/src/semantic/`。
- **后端**：`compiler/src/codegen/llvm_codegen.py` 直接生成 LLVM IR，并由 `llvmlite` 写出对象文件。
- **工具链**：`cli/ez.py` 已支持 `init`、`build`、`run`、`test`、`fmt`、`install`、`release`。
- **标准库与运行时**：`packages/std/*.ez` 提供上层 API，`packages/std/native/*.c` 与 `packages/std/emcc/*.js` 提供平台实现。

## 主要缺口

1. **编译器源码仍依赖宿主 Python**：语义分析、IR 生成、CLI 逻辑尚未迁移到 EzLang。
2. **缺少 EzLang 原生前端库**：还没有 EzLang 版 lexer、parser、AST、诊断和源码位置模型。
3. **缺少可复用 IR 构建能力**：当前后端绑定在 Python `llvmlite` 上，EzLang 需要先能生成文本 LLVM IR，后续再接入 bitcode/object 生成。
4. **缺少自举验证命令**：需要固定 stage0、stage1、stage2 的构建与产物比对流程。
5. **运行时仍有 C/JS 平台层**：这不阻止编译器自举，但需要明确哪些平台 ABI 可以保留为外部运行时边界。

## 分阶段计划

### 阶段 0：冻结宿主编译器能力

- 建立 `ez bootstrap-status`，持续暴露自举路线状态。
- 将现有 Python 编译器视为 stage0，并保持 `pytest`、`ez build`、`ez test` 可作为回归基线。
- 增加自举路线文档，明确哪些模块需要迁移、哪些 runtime 边界可以暂留 C/JS。

**验收**：`ez bootstrap-status` 能报告路线文档、宿主编译器、标准库和运行时源码状态。

### 阶段 1：EzLang 前端库

- 新建 `compiler-ez/frontend/`，实现 EzLang 版 token、lexer、AST 与诊断结构；当前已具备可由 stage0 编译的 `token.ez`、`diagnostic.ez`、`ast.ez`、`lexer.ez`、`parser.ez`，能通过 `readToken` 连续扫描空白、行注释、标识符/关键字、类型名、整数、字符串和单字节符号，并能解析顶层 `struct` / `const` 声明摘要、结构体字段数和 const 函数字面量参数数。
- `compiler-ez/frontend/symbols.ez` 已开始阶段 2 雏形：可把 parser 摘要转换成最小符号表，并按名称查询结构体/const 符号、字段/参数计数以及字段/参数名称。
- `compiler-ez/frontend/analyzer.ez` 提供最小语义分析入口：可循环解析顶层声明、构建动态符号表、返回错误计数，并支持按名称查询符号；旧的 `analyzeTwoDecls` / `makeSymbolTable2` 两声明入口已移除，避免继续把“两个声明”当成结构性限制。
- 顶层符号表、结构体字段名集合与函数参数名集合已迁移为动态 `Dict`，不再保留 `first` 到 `eighth` 这类固定槽位；当前自检覆盖 10 个顶层声明与 40 个字段/参数的查询，明确验证超过 8 个成员后仍能按名称查询末尾成员。
- parser 的局部摘要也已从单槽逐步迁移到动态 `Dict`：当前覆盖局部字符串、局部整数、调用结果、token kind、AST/符号名称以及局部表达式摘要；已支持多个局部变量、整数别名、表达式别名、调用结果别名，以及这些摘要参与返回、加法和三元比较的若干组合；当前自检已覆盖第 10 个局部变量由第 9 个局部变量参与表达式后返回，并覆盖真实 lexer 中的括号逻辑三元 `return (firstCode >= 65 && firstCode <= 90) ? tokenTypeIdentifier : tokenIdentifier;`，避免再退回固定槽或首个局部覆盖。
- 自举模板链路已把局部调用返回门禁扩展到 40 个局部调用，并移除局部调用扫描里的 32 次预算；当前 stage2/stage3 模板通过“解析 return 局部名 → 精确查找对应局部调用 → 解析被调函数返回值”的流程处理局部调用，支持目标函数位于 40 个前置声明之后，也支持多个 `let` 局部调用后继续匹配目标调用，不再依赖固定局部调用槽位或固定扫描上限。普通局部整数返回也已覆盖 40 个 `const` / `let` 声明，返回名使用精确匹配，避免 `slot4` 误命中 `slot40`。
- parser 已开始把 `from ... import { ... };` 作为正式 import 声明解析，而不是简单跳过；当前可收集 import 列表中的多个名称，并在自举 fixture 中验证 import 后续声明仍可继续解析。
- parser 已支持 `type Name = ...;` 顶层类型别名声明的最小解析，并可把类型别名加入符号摘要；当前自举 fixture 覆盖标准库中类似 `type Headers = { [key: Str]: Str };` 的形态。
- parser 已支持 `declare const name: (...) => ...;` 顶层外部声明的最小解析，可收集声明名称与参数名，并把声明加入符号摘要；当前自举 fixture 覆盖 `declare const fmtFormat: (template: Str, args: Str[]) => Str;`。
- parser 已支持 `extern "..." for platform;` 顶层平台依赖声明的最小解析；analyzer 会识别但不把 extern 加入普通符号表，避免同一 native 资源多平台声明产生重复符号错误。
- lexer/parser 已支持 `true` / `false` 布尔字面量的最小返回摘要，当前映射为 `1` / `0`，用于覆盖自举前端源码中大量 `Bool` 辅助函数的返回形态。
- parser/analyzer 已支持 `return TypeName(...);` 的结构体构造返回摘要，并把构造类型名传入符号表；当前自举 fixture 覆盖 `return Result(ok = true, value = 7);` 并验证 `returnConstructName == "Result"`。
- parser/analyzer 已支持普通函数调用返回摘要与成员访问返回摘要：`return strLength(value = source);` 会记录 `returnCallName`，`return result.token;` 会记录 `returnMemberName`；这些检查已放入实际运行的 stage1 smoke，防止只编译 fixture 而没有执行断言。
- parser/analyzer 已支持普通标识符返回摘要：`return cursor;` 会记录 `returnIdentifierName`；当前 stage1 smoke 覆盖 `LexerState` 参数直接返回，避免真实 lexer/parser 辅助函数仍被当成空返回摘要。
- parser/analyzer 已支持泛型函数调用返回摘要：`return dictHas<Str, Bool>(...);` 会跳过 `<...>` 泛型参数并记录 `returnCallName == "dictHas"`；当前 stage1 smoke 覆盖真实符号表辅助函数常用形态。
- parser/analyzer 已支持标识符与整数字面量的布尔比较返回摘要：`return code >= 48;` 会记录左侧标识符、比较运算符和右侧整数；当前 stage1 smoke 覆盖 lexer 中字符分类函数的常用形态。
- parser/analyzer 已支持字符串字面量返回摘要：`return "";` 会记录原始字符串 token 文本；当前 stage1 smoke 覆盖 parser 中空字符串辅助返回的常用形态。
- lexer 已支持 `&&` / `||` 两字节符号；parser/analyzer 已支持两个标识符-整数比较组成的逻辑返回摘要：`return code >= 48 && code <= 57;` 会记录逻辑运算符、左右比较运算符与整数边界，覆盖 lexer 数字分类函数形态。
- parser/analyzer 已支持成员访问条件的三元返回摘要：`return compiled.ok ? 0 : 1;` 会记录对象名、成员名以及 then/else 整数；当前 stage1 smoke 覆盖 CLI 编译结果状态返回形态。
- parser/analyzer 已支持括号包裹的逻辑比较条件三元返回摘要：`return (firstCode >= 65 && firstCode <= 90) ? tokenTypeIdentifier : tokenIdentifier;` 会记录左标识符、两段比较、逻辑操作符以及 token 常量 then/else；当前 stage1 smoke 覆盖真实 lexer 类型标识符分类形态。
- parser/analyzer 已支持两个调用结果之间的逻辑返回摘要：`return isAlpha(code = code) || isDigit(code = code);` 会记录左右调用名和逻辑操作符；当前 stage1 smoke 覆盖真实 lexer 字母数字分类形态。
- parser/analyzer 已支持调用结果成员访问后的比较返回摘要：`return requireSymbol(result = result, name = name).kind != symbolMissing;` 会记录调用名、成员名、比较符与符号常量；当前 stage1 smoke 覆盖真实 analyzer 符号存在性检查形态。
- parser/analyzer 已支持保护式早返回摘要：`(symbol.kind != symbolConst) ? { return emptySymbol(); }; return symbol;` 会记录守卫成员比较、早返回调用以及最终返回标识符；当前 stage1 smoke 覆盖真实 analyzer 主函数符号提取形态。
- parser/analyzer 已支持字典查询保护式返回摘要：`(dictHas<Str, Symbol>(this = #table.items, key = name)) ? { return table.items[name]; }; return emptySymbol();` 会记录字典查询调用、对象成员、索引名和 fallback 调用；当前 stage1 smoke 覆盖真实符号表查询形态。
- parser/analyzer 已支持否定成员保护式返回摘要：`(!result.ok) ? { return emptySymbol(); }; return makeSymbolMembers(...);` 会记录被否定对象、成员、早返回调用与 fallback 构造调用；当前 stage1 smoke 覆盖真实符号表从 parse 结果构造符号的入口形态。
- parser/analyzer 已支持布尔保护式早返回摘要：`(symbol.kind == symbolMissing) ? { return false; }; return true;` 会记录成员比较与 then/else 布尔值；当前 stage1 smoke 覆盖真实符号表 `addSymbol` 的缺失符号短路形态。
- parser/analyzer 已支持嵌套成员保护式返回摘要：`(result.node.kind == astStructDecl) ? { return makeSymbolMembers(...); }; return emptySymbol();` 会记录嵌套成员路径、AST 常量、分支调用与 fallback 调用；当前 stage1 smoke 覆盖真实 `symbolFromParse` 声明分类分支形态。
- parser/analyzer 已开始记录同形多分支分类摘要：`astStructDecl` 后继续出现 `astConstDecl` 分支时，会记录第二个 AST 常量，避免只把第一个分类分支当成整段函数摘要；当前 stage1 smoke 覆盖真实 `symbolFromParse` 的连续声明分类形态。
- parser/analyzer 已支持连续同形分类分支的常量集合摘要：完整 `symbolFromParse` 中 `astStructDecl`、`astConstDecl`、`astImportDecl`、`astTypeDecl`、`astDeclareDecl`、`astExternDecl` 六个分支会汇总为 `|3|4|2|12|13|14|`，当前 stage1 smoke 覆盖真实符号分类函数的完整分支集合。
- parser/analyzer 已支持泛型调用参数中的成员字典摘要：`return dictHas<Str, Bool>(this = #symbol.fieldNames, key = name);` 会记录调用名、对象名、成员名和 key 标识符；当前 stage1 smoke 覆盖真实 `symbolHasField` 查询形态，后端与模板门禁也已扩展到同形 `paramNames` / `localNames` 查询。
- stage1 smoke 已直接读取并分析完整 `compiler-ez/frontend/symbols.ez`，并断言 `Symbol`、`SymbolTable`、`findSymbol`、`symbolFromParse`、`addSymbol`、`symbolHasParam` 等关键符号都可进入 Ez 版符号表；这把前面的单形态摘要能力串到了真实文件级分析门禁上。
- stage1 smoke 已直接读取并分析完整 `compiler-ez/frontend/analyzer.ez`，除 `AnalyzeResult`、`analyzeTopLevel`、`hasSymbol` 外，也断言 `requireSymbol` 与 `requireMainConstSymbol` 可进入 Ez 版符号表，形成 analyzer 文件级门禁。
- stage1 smoke 已直接读取并分析完整 `compiler-ez/frontend/parser.ez`，除 `ParserState`、`ParseResult`、`parseDeclaration` 外，也断言 `functionReturnExprSummary`、`collectFunctionParamNames`、`collectStructFieldNames`、`parseConstDecl` 可进入 Ez 版符号表，形成 parser 文件级门禁。
- stage1 smoke 已直接读取并分析完整 `compiler-ez/frontend/lexer.ez`，除 `LexerState`、`TokenResult`、`newLexer`、`readToken` 外，也断言 `classifyIdentifier`、`classifySingleByte`、`isAlpha`、`isDigit`、`charCode` 可进入 Ez 版符号表，形成 lexer 文件级门禁。
- stage1 smoke 已直接读取并分析完整 `compiler-ez/frontend/token.ez`、`ast.ez`、`diagnostic.ez`，并断言 token 常量、AST 声明常量、`makeSpan`、`makeAstNode`、`errorDiagnostic`、`warningDiagnostic` 等基础前端符号可进入 Ez 版符号表，形成基础数据结构文件级门禁。
- stage1 smoke 已为 lexer 增加最小 token 序列 golden 门禁：`"  // comment\nstruct Parser {"` 必须跳过空白/注释，依次产出 `struct` 关键字、`Parser` 类型标识符、`{` 符号与 EOF，并校验首个 token 的行列位置。
- stage1 smoke 已为 parser 增加最小声明 AST 摘要 golden 门禁：`struct Parser { source: Str; offset: I64; }; const main = ...` 必须产出 `Parser` 结构体节点、`|source|offset|` 字段摘要、后继 `const` token、`main` 常量节点、`|argc|name|` 参数摘要与最终 EOF。
- stage1 smoke 已为 parser 增加错误恢复 golden 门禁：非法声明 `???; const main = ...` 必须返回 `ok = false`、空模块节点，错误节点行列固定在 `1:1`，并把 next 恢复到后续 `const` 声明开头及第 6 列。
- Ez 版后端已开始直接消费 parser/analyzer 摘要生成 IR，而不只依赖内嵌 CLI 模板字符串扫描；当前 stage1 门禁覆盖局部整数参与真实 lexer 形态的括号逻辑三元 `return (firstCode >= 65 && firstCode <= 90) ? tokenTypeIdentifier : tokenIdentifier;`，会从摘要发射两段 `icmp`、`and i1` 和 `select`；也已覆盖两个零参调用组成的 `call-logical` 摘要 `return isAlpha() || isDigit();`，以及局部结构体布尔字段三元 `return compiled.ok ? 0 : 1;`，避免后端退化为只发射左侧调用或无法消费已有成员三元摘要。
- Ez 版 analyzer 已在 `AnalyzeResult` 中接入动态 `List<Diagnostic>`，并保留前两个错误摘要兼容字段；stage1 smoke 通过独立 `smokeDiagnostics` 覆盖非法声明诊断列表长度、两个列表元素消息、两个元素的嵌套 `span.line` / `span.column`，并覆盖重复顶层符号、重复结构体字段、重复函数参数、`return missing;` 未定义标识符写入 `List<Diagnostic>` 的 message/span golden；parser/symbols 已把函数局部名收集进动态 `localNames`，analyzer 也把 import 列表纳入可见名集合，避免合法 `return local;` 与 `return importedName;` 被误报；返回已知局部变量或参数时也会按变量/参数类型与函数声明返回类型对齐，并通过 `const copied: Str = "bad"; return copied;` 与 `const bad = (copied: Str): I32 => { return copied; };` golden 覆盖 `return type mismatch`；parser/symbols 现在还会收集结构体字段、函数参数、函数返回值和类型别名右侧的动态类型引用摘要，analyzer 会用内建类型、import 名以及已声明的 `struct` / `type` 名检查缺失类型，并通过 `const usesMissingType = (value: MissingType): I32 => ...` 诊断 golden 覆盖 `undefined type`；parser/symbols 还会记录函数参数到类型名、函数声明返回类型名、局部结构体构造变量到类型名、显式局部变量到类型名的动态映射，analyzer 已能对 `return 参数.字段;` 和 `return 局部构造变量.字段;` 中明确指向本文件 `struct` 的访问做字段存在性检查，并通过 `return result.firstErrorMessage;`、`return result.missing;` 诊断 golden 覆盖 `unknown field`；`return 参数.字段;` 与 `return 局部构造变量.字段;` 还会按字段类型与函数声明返回类型对齐，并通过 `return result.label;` golden 覆盖 `return type mismatch`；对显式基本类型局部变量和基本类型参数的点访问也会产生 `non-member field`，当前通过 `const copied: I32 = 1; return copied.v;` 与 `const bad = (copied: I32): I32 => { return copied.v; };` golden 覆盖；返回结构体构造表达式的命名参数现在也会按结构体字段校验，并通过 `return Result(ok = true, missing = 7);` golden 覆盖 `unknown construct field`；返回结构体构造表达式的整体类型也会与函数声明返回类型对齐，并通过 `const bad = (): I32 => { return Result(ok = true); };` golden 覆盖 `return type mismatch`；显式非 `Str` 返回类型直接返回字符串字面量会产生 `return type mismatch`，并通过 `const bad = (): I32 => { return "bad"; };` golden 覆盖；返回调用表达式的被调函数返回类型也会与当前函数声明返回类型对齐校验，并通过 `const make = (): Str => { return "ok"; }; const bad = (): I32 => { return make(); };` golden 覆盖 `return type mismatch`；显式局部变量初始化为不兼容字面量、不兼容调用返回值或不兼容结构体构造表达式会产生 `local init type mismatch`，当前通过 `const copied: I32 = "bad";`、`const copied: Str = 1;`、`const copied: I32 = make();` 与 `const copied: Other = Result(ok = true);` golden 覆盖，并允许整数 literal 写入整数族显式类型；局部初始化右侧结构体构造表达式中的命名实参会按结构体字段类型逐项对齐校验，字段值支持字面量和零参调用返回值，并通过 `const copied: Result = Result(count = "bad");` 与 `const copied: Result = Result(count = make());` golden 覆盖 `construct field type mismatch`；显式局部变量后续赋值为不兼容字面量、不兼容调用返回值或不兼容结构体构造表达式会产生 `assign type mismatch`，当前通过 `let copied: Str = "ok"; copied = 1;`、`let copied: I32 = 0; copied = make();` 与 `copied = Result(ok = true);` golden 覆盖；赋值右侧结构体构造表达式中的命名实参会按结构体字段类型逐项对齐校验，字段值支持字面量和零参调用返回值，并通过 `copied = Result(count = "bad");` 与 `copied = Result(count = make());` golden 覆盖 `construct field type mismatch`；保护式分支返回中的字面量分支类型不一致会产生 `branch type mismatch`，当前通过 `(1 == 1) ? { return true; }; return 0;` golden 覆盖；整数三元分支返回也会与函数声明返回类型对齐，并通过 `const bad = (): Bool => { (1 == 1) ? { return 1; }; return 0; };` golden 覆盖 `return type mismatch`；返回调用表达式和语句调用表达式中的命名实参会按动态实参列表与目标函数参数类型逐项对齐校验，当前支持字面量、已知局部变量实参（含显式 `Str`、整数与 `Bool` 局部，以及语句调用中的隐式字面量局部）、零参调用返回值实参和结构体构造实参，并通过 `return greet(count = "bad");`、`return greet(count = "bad", label = "ok");`、`const label: Str = "bad"; return greet(count = label);`、`const flag: Bool = true; return greet(count = flag);`、`return greet(count = make());`、`return greet(value = Other(count = 1));`、`greet(count = make()); return 0;`、`greet(value = Other(count = 1)); return 0;`、`greet(count = "bad"); return 0;`、嵌套块内 `(1 == 1) ? { greet(count = "bad"); }; return 0;` 与 `const label = "bad"; greet(count = label); return 0;` golden 覆盖 `call arg type mismatch`；调用实参中的结构体构造表达式字段也会按结构体字段类型逐项对齐校验，字段值支持字面量和零参调用返回值，并通过 `return greet(value = Result(count = "bad"));`、`greet(value = Result(count = "bad")); return 0;`、`return greet(value = Result(count = make()));` 与 `greet(value = Result(count = make())); return 0;` golden 覆盖 `construct field type mismatch`；返回结构体构造表达式中的命名实参字面量也会按动态字段列表与结构体字段类型逐项对齐校验，并通过 `return Result(count = "bad");` 与 `return Result(count = 1, label = 7);` golden 覆盖 `construct field type mismatch`；返回结构体构造表达式中的命名实参为零参调用时，也会按被调函数返回类型与结构体字段类型对齐，并通过 `return Result(count = make());` golden 覆盖 `construct field type mismatch`，同时允许整数 literal 写入 `I8/I32/I64/U8/U32/U64` 字段，避免误伤 `LexerState(offset = 0)` 这类源码；`compiler-ez/fixtures/diagnostics.ez` 提供同一诊断列表文件级 fixture。
- Ez 版 analyzer 已把显式局部变量类型纳入 `undefined type` 检查，并覆盖字面量初始化与结构体构造初始化两条路径；当同一函数同时存在未知局部类型和其他可见类型初始化不匹配时，仍会保留独立的 `local init type mismatch` 诊断，避免用函数级抑制吞掉无关错误。
- 宿主 Python 编译器已将结构体缺失字段访问从 warning 升级为 error，并补充回归测试，避免语义分析漏报后在 LLVM codegen 阶段崩溃。
- 先覆盖当前语法中编译器自身所需的最小子集：模块、声明、类型、表达式、控制流、函数调用、结构体。
- 继续扩大 Ez 版 `List<Diagnostic>` golden 到更多语义错误类型，例如分支表达式与泛型实例化中的类型兼容错误，并逐步对齐宿主编译器消息。

**验收**：EzLang 前端可以解析自举编译器源码子集，并用 stage0 编译测试程序通过。

### 阶段 2：EzLang 语义分析

- 迁移类型表示、作用域、符号表、导入解析和基础类型检查。
- 优先支持编译器源码需要的类型：基本类型、函数类型、结构体、数组/List、可选类型、泛型实例化。
- 语义错误输出对齐 Python 版本的关键诊断。

**验收**：EzLang 语义分析器可分析自举编译器源码，并通过与 stage0 的诊断对照测试。

### 阶段 3：EzLang LLVM IR 文本后端

- 实现最小 LLVM IR 文本 emitter，先不直接写 object。
- 复用现有 CLI 链接流程：EzLang 后端输出 `.ll`，再由宿主工具链生成 `.o` 与可执行文件。
- 优先覆盖编译器自身需要的 IR：函数、基本块、局部变量、调用、结构体、字符串、分支、循环。

**验收**：EzLang 编写的小型编译器片段能生成 LLVM IR，并通过现有 `_emit_object`/链接流程执行。

### 阶段 4：Stage1 编译器

- 将 EzLang 前端、语义分析和 IR 后端组合成 `ezc.ez`。
- `stage0` Python 编译器编译 `ezc.ez` 得到 stage1 编译器。
- stage1 至少能编译 examples、标准库声明层和自举编译器源码。

**验收**：`stage1/ezc` 能独立编译指定 EzLang 测试集，结果与 stage0 行为一致。

### 阶段 5：Stage2 稳定自举

- stage1 编译 `ezc.ez` 得到 stage2。
- 当前 `bootstrap-check` 已把 stage1 生成的 `compiler-ez/index.ez` LLVM IR 链接为 `stage2-ezc`，运行 smoke，并让 stage2 真实读取源码文件，产出 `stage3-compiler-index.ll` 以及直接整数返回、局部 `const/let`、局部二元表达式、四则二元表达式、左右侧优先级表达式、显式左右分组表达式、比较三元表达式（六种整数比较谓词已跨 stage2→stage4 覆盖）、块三元表达式、零参调用、两个零参调用逻辑或、调用结果参与加法/三元比较等 stage3 样例 IR；这些 IR 会链接运行并做逐项重复编译比对与 manifest 比对。
- stage3 编译器当前还能继续编译 smoke 子集，产出 stage4 样例 IR 并逐项链接运行；`bootstrap-check` 会写出 `stage4-manifest.txt` 与 `stage4-repeat-manifest.txt`，并要求每个 `stage4-*.repeat.ll` 与首次输出完全相同。stage3 的内嵌模板编译器已覆盖局部二元表达式、六种整数比较谓词三元、两个零参调用逻辑或、调用结果参与加法和调用结果参与 `>=`/`==` 三元比较，`const isAlpha = (): I32 => { return 1; }; const isDigit = (): I32 => { return 0; }; const main = (): I32 => { return isAlpha() || isDigit(); };` 会生成两个函数定义、两次 `call`、`or i1` 与 `zext`。
- stage2 当前仍是受限的源码识别与模板发射路径，但已支持真实读取源码后的任意直接整数字面量 `return <n>;`、局部整数字面量 `const/let name = n; return name;`、局部整数别名 `const second = first; return second;`、局部二元表达式 `const value = <a> + <b>; return value;`、任意整数字面量二元表达式 `return <a> <op> <b>;`（`+`、`-`、`*`、`/`）、右侧高优先级三项表达式 `return <a> (+|-) <b> (*|/) <c>;`、左侧高优先级三项表达式 `return <a> * <b> + <c>;`、显式左右分组表达式 `return (<a> + <b>) * <c>;`、`return <a> * (<b> + <c>);`、比较三元表达式、块三元表达式、局部结构体布尔字段三元 `return compiled.ok ? 0 : 1;`、受限的成员保护式早返回、任意零参整数返回函数的局部调用 `const value = callee(); return value;`、两个顶层零参整数返回函数的直接逻辑或 `return left() || right();`，以及调用结果加法/三元比较 `const value = callee(); return value + <n>;`、`const value = callee(); return value (>=|==) <n> ? <a> : <b>;` 发射；字符串相等三元 `return strEqual(a = "blue", b = "blue") ? 0 : 1;`、单个局部字符串参与相等三元 `const color = "blue"; return strEqual(a = color, b = "blue") ? 0 : 1;`、两个局部字符串参与相等三元 `const left = "blue"; const right = "blue"; return strEqual(a = left, b = right) ? 0 : 1;`，以及带转义引号/换行的字符串相等三元 `"a\"b"`、`"a\nb"` 也已进入 stage2/stage3/stage4 门禁，当前先保留字符串常量并降为常量真条件，避免过早引入 `strEqual` 运行时链接依赖。旧的 `answer()`、`return 7`、`1 + 2`、`main = 0` 等固定 stage3 IR 常量已移除。尚未把完整 Ez 前端摘要真正降到通用 IR。`bootstrap-check` 已要求未支持源码失败，避免静默生成默认 `main = 0` 掩盖缺口。
- stage1、stage2 与 stage4 bootstrap 样例门禁已覆盖局部整数直接参与返回表达式，以及局部整数参与表达式后返回别名；当前模板识别已从固定 `+` 扩展到 `+`/`-`/`*`/`/` 四则，测试用非固定命名的 `return left <op> right;` 与 `const base = ...; const result = base <op> ...; return result;` 覆盖加减乘除，防止再次退化为第一个局部整数返回，并要求跨代重复编译 IR 稳定。
- stage1、stage2 与 stage4 还覆盖了两个局部整数共同参与表达式再返回别名的形态：`const left = ...; const right = ...; const result = left <op> right; return result;`，其中 `<op>` 已覆盖 `+`、`-`、`*`、`/`，验证 parser/analyzer 的动态局部摘要能继续传递到模板发射与跨代 repeat IR。
- Ez 后端已开始把 lexer 的括号逻辑三元摘要推进到多阶段模板门禁：`const firstCode = 70; return (firstCode >= 65 && firstCode <= 90) ? tokenTypeIdentifier : tokenIdentifier;` 现在要求 stage1、stage2 与 stage4 都发射 `%leftCond`、`%rightCond`、`and i1` 与 `select`，并通过 repeat IR 稳定性检查。
- Ez 后端也已把成员访问条件三元摘要推进到多阶段模板门禁：`const compiled = CompileResult(ok = true); return compiled.ok ? 0 : 1;` 现在要求 stage1、stage2 与 stage4 都发射 `select i1 %cond, i32 0, i32 1`，并通过 repeat IR 稳定性检查。
- Ez 后端已把局部结构体整数字段成员返回推进到多阶段模板门禁：`const result = ReadResult(token = 7); return result.token;` 现在要求 stage1、stage2 与 stage4 都发射 `ret i32 7`，验证 parser/analyzer 摘要到后端发射与内嵌模板链路保持一致。
- Ez 后端已把局部结构体布尔字段成员返回推进到多阶段模板门禁：`const result = Result(ok = true); return result.ok;` 现在要求 stage1、stage2 与 stage4 都发射 `ret i32 1`，验证布尔成员值也能通过 parser/analyzer 摘要直接进入后端发射。
- Ez 后端已把受限的布尔成员保护式早返回推进到多阶段模板门禁：`const symbol = Symbol(kind = 2); (symbol.kind == symbolMissing) ? { return false; }; return true;` 现在要求 Ez emitter、stage2 模板、内嵌 stage3 模板、stage1 smoke、stage3->stage4 与 stage2->stage3 smoke 都发射 `icmp eq i32 2, 0` 与 `select i1 %cond, i32 0, i32 1` 并运行返回 1。当前边界是局部结构体构造里的整数字段常量参与比较，尚未支持真实结构体参数字段加载或结构体返回分支。
- Ez 后端已把受限的保护式调用早返回推进到多阶段模板门禁：`const symbol = Symbol(kind = 2); (symbol.kind != symbolConst) ? { return emptySymbol(); }; return symbol;` 现在要求 Ez emitter、stage2 模板、内嵌 stage3 模板、stage1 smoke、stage3->stage4 与 stage2->stage3 smoke 都发射 `icmp ne i32 2, 2` 与 `select i1 %cond, i32 0, i32 2` 并运行返回 2。当前这是为真实 `requireMainConstSymbol` 这类摘要铺路的受限退化：早返回调用必须是零参整数摘要，最终返回的结构体局部暂用其 `kind` 整数字段摘要表示，还不是完整结构体返回 ABI。
- Ez 后端已把受限的否定布尔成员保护式调用返回推进到多阶段模板门禁：`const result = Result(ok = true); (!result.ok) ? { return emptySymbol(); }; return makeSymbolMembers();` 现在要求 Ez emitter、stage2 模板、内嵌 stage3 模板、stage1 smoke、stage3->stage4 与 stage2->stage3 smoke 都发射 `icmp eq i32 1, 0` 与 `select i1 %cond, i32 0, i32 2` 并运行返回 2。当前这是为真实 `symbolFromParse` 中 `(!result.ok) ? { return emptySymbol(); }; return makeSymbolMembers(...);` 铺路的受限退化：守卫对象必须来自局部结构体构造的 Bool 成员常量，两个分支调用必须能退化为零参整数摘要，还不是完整结构体构造返回、参数传递或真实字段加载。
- Ez 后端已把受限的嵌套成员保护式调用返回推进到多阶段模板门禁：`const result = Result(node = Node(kind = 3)); (result.node.kind == astStructDecl) ? { return makeSymbolMembers(); }; return emptySymbol();` 现在要求 Ez emitter、stage2 模板、内嵌 stage3 模板、stage1 smoke、stage3->stage4 与 stage2->stage3 smoke 都发射 `icmp eq i32 3, 3` 与 `select i1 %cond, i32 2, i32 0` 并运行返回 2。当前这是为真实 `symbolFromParse` 中 `result.node.kind == ...` 多分支形态铺路的受限退化：嵌套字段值必须来自局部结构体构造中的 `Type(field = Type(kind = <int>))` 常量摘要，两个分支调用必须能退化为零参整数摘要，还不是完整嵌套结构体 ABI、参数传递或真实字段加载。
- Ez 后端已把受限的同形多分支分类返回推进到多阶段模板门禁：`(result.node.kind == astStructDecl) ? { return makeSymbolMembers(); }; (result.node.kind == astConstDecl) ? { return makeSymbolMembers(); }; return emptySymbol();` 现在要求 Ez emitter、stage2 模板、内嵌 stage3 模板、stage1 smoke、stage3->stage4 与 stage2->stage3 smoke 都发射 `icmp eq i32 4, 3`、`icmp eq i32 4, 4`、`or i1 %leftCond, %rightCond` 与 `select i1 %cond, i32 2, i32 0` 并运行返回 2。当前只覆盖两个固定 AST 分类常量、同一个嵌套成员值、同一个 then 调用和一个 fallback 调用，用于把 `symbolFromParse` 的连续分类分支继续推进到可创建 IR 产物；还不是完整任意长度分支链、通用控制流 lowering、结构体返回 ABI 或真实参数字段加载。
- Ez 后端已把真实 `symbolFromParse` 摘要出的六分类集合继续推进到多阶段模板门禁：`astStructDecl | astConstDecl | astImportDecl | astTypeDecl | astDeclareDecl | astExternDecl` 现在要求 Ez emitter、stage2 模板、内嵌 stage3 模板、stage1 smoke、stage3->stage4 与 stage2->stage3 smoke 都能为 `kind = 14` 发射六个 `icmp eq`、分组 `or i1 %cond0123, %cond45` 与 `select i1 %cond, i32 2, i32 0` 并运行返回 2。当前仍是固定六分类、同一个嵌套成员值、同一个 then 调用和一个 fallback 调用的自举切片，用来验证任意构建 hook context 可通过 emitter 创建 IR 产物；还不是独立 emitter 阶段、任意长度分支链、通用控制流 lowering、结构体返回 ABI 或真实参数字段加载。
- Ez 后端已把受限的字典查询保护式返回推进到多阶段模板门禁：`const table = SymbolTable(items = symbolConst); const name = "main"; (dictHas<Str, Symbol>(this = #table.items, key = name)) ? { return table.items[name]; }; return emptySymbol();` 现在要求 Ez emitter、stage2 模板、内嵌 stage3 模板、stage1 smoke、stage3->stage4 与 stage2->stage3 smoke 都发射 `icmp ne i32 2, 0` 与 `select i1 %cond, i32 2, i32 0` 并运行返回 2。当前这是为真实 `findSymbol` 中 `dictHas(... table.items ...) ? return table.items[name]` 铺路的受限退化：`SymbolTable(items = symbolConst)` 只被记录为 `table.items == 2` 的构建期整数摘要，`dictHas` 条件退化为命中值非零，fallback 必须是零参整数摘要；还不是完整 Dict、key 查找、索引访问或结构体返回 ABI。
- Ez 后端已把受限的泛型成员字典查询布尔返回推进到多阶段模板门禁：`const symbol = Symbol(fieldNames = true); const name = "kind"; return dictHas<Str, Bool>(this = #symbol.fieldNames, key = name);` 现在要求 Ez emitter、stage2 模板、内嵌 stage3 模板、stage1 smoke、stage3->stage4 与 stage2->stage3 smoke 都发射 `icmp ne i32 1, 0` 与 `select i1 %cond, i32 1, i32 0` 并运行返回 1；同形 `paramNames = false` 也要求发射 `icmp ne i32 0, 0` 并运行返回 0，`localNames = true` 要求返回 1，避免模板路径写死 `fieldNames` 或 `true`。当前这是为真实 `symbolHasField` / `symbolHasParam` / `symbolHasLocal` 中 `dictHas<Str, Bool>(this = #symbol.fieldNames, key = name)` 铺路的受限退化：`Symbol(fieldNames = true)` / `Symbol(paramNames = false)` / `Symbol(localNames = true)` 只被记录为 `symbol.<member> == 1/0` 的构建期命中值摘要，analyzer 仅允许用 `Bool/I32` 摘要填充 `Dict` 字段以支持该自举切片；还不是完整 Dict、key 查找、结构体参数字段加载或运行时字典 ABI。
- Ez 后端已把 Bool 字面量直接返回推进到多阶段模板门禁：`const main = (): Bool => { return true; };` 现在要求 stage1、stage2 与 stage4 都发射 `ret i32 1`，验证 parser/analyzer 已有布尔字面量摘要能通过内嵌模板链路稳定传递。
- Ez 后端已把局部 Bool 字面量返回推进到多阶段模板门禁：`const ok = true; return ok;` 现在要求 stage1、stage2 与 stage4 都发射 `ret i32 1`，并用定向模板测试覆盖 `false` 分支发射 `ret i32 0`，让真实前端源码中常见的布尔局部别名返回不再退化为不可发射摘要。
- Ez 后端已把局部 Bool 重赋值返回推进到多阶段模板门禁：`let ok = false; ok = true; return ok;` 现在要求 stage1、stage2 与 stage4 都发射 `ret i32 1`，并用定向 Ez emitter 与模板测试覆盖反向赋值 `true -> false` 发射 `ret i32 0`，避免 parser 继续使用初始化时的 Bool 摘要。
- Ez 后端已把局部 Bool 别名赋值返回推进到多阶段模板门禁：`let ok = false; const alias = true; ok = alias; return ok;` 现在要求 stage1、stage2 与 stage4 都发射 `ret i32 1`，反向 `let ok = true; const alias = false; ok = alias; return ok;` 也要求跨阶段发射 `ret i32 0`，验证赋值右侧为已知 Bool 局部时 parser 会传播最新摘要，而不是保留左侧旧值。
- Ez pipeline 已开始把局部整数逻辑比较布尔返回从 parser/analyzer 摘要直接推进到后端发射：`const code = 50; return code >= 48 && code <= 57;` 现在要求 Ez emitter、stage1 编译器、stage2 模板编译器与内嵌 stage3 模板编译器都发射两段 `icmp`、`and i1` 与 `zext i1 %cond to i32`，并链接运行返回 1。当前这是“构建 hook context 可通过 emitter 创建 IR 产物”的自举切片，不是新增独立 emitter 阶段；stage2/stage3 仍暂由受限模板识别兜底，尚未覆盖参数加载或通用表达式 lowering。
- Ez 后端已把参数参与逻辑布尔返回的 lexer helper 形态推进到多阶段模板门禁：`const isDigit = (code: I32): Bool => { return code >= 48 && code <= 57; };` 现在要求 Ez emitter、stage2 模板编译器与内嵌 stage3 模板编译器都发射 `define i32 @isDigit(i32 %code)`、两段 `icmp`、`and i1` 与 `zext i1 %cond to i32`。Ez emitter 侧已不再把 helper 固定为 `isDigit`，而是通过符号表的顶层名称索引扫描任意命名的单参数逻辑布尔 helper，例如 `isHex`；同时 Ez emitter、stage2 模板编译器与内嵌 stage3 模板编译器都已支持单参数直接返回摘要 `const identity = (value: I32): I32 => { return value; };`，可发射 `ret i32 %value`，并能为 `const main = (): I32 => { return identity(value = 7); };` 和 `const main = (): I32 => { const value = 7; return identity(value = value); };` 发射 `call i32 @identity(i32 7)` 与 `ret i32 %tmp`。Ez emitter、stage2 模板编译器与内嵌 stage3 模板编译器也已支持 `const main = (): Bool => { return isDigit(code = 55); };` 和 `const main = (): Bool => { const code = 55; return isDigit(code = code); };` 这类直接调用单参数逻辑 helper 的受限形态，会发射 `call i32 @isDigit(i32 55)` 并把 helper 返回值作为 `main` 返回值；direct-call 的命名实参不再固定为 `value` 或 `code`，例如 `identity(input = 9)`、`isDigit(digit = 55)` 也能通过 stage2/stage3 模板门禁，但仍要求调用处唯一命名实参与函数唯一参数同名。当前仍是单参数 helper 的受限参数加载和直接调用切片，direct-call 实参值只覆盖整数字面量和 `main` 内已知局部整数，用来推进任意构建 hook context 可创建目标 IR 产物；还不是通用函数参数 ABI lowering、多参数表达式 lowering、任意实参表达式、真正摘要驱动的模板路径或完整调用链传参。
- Ez 后端已把单参数 lexer helper 的受限调用链推进到多阶段模板门禁：`const isAlpha = (code: I32): Bool => { return code >= 65 && code <= 90; }; const isDigit = (code: I32): Bool => { return code >= 48 && code <= 57; }; const main = (): Bool => { const code = 55; return isAlpha(code = code) || isDigit(code = code); };` 现在要求 Ez emitter、stage2 模板编译器与内嵌 stage3 模板编译器都发射两个 `define i32 @...(i32 %code)`、两次带 `i32 55` 实参的 `call`、`or i1` 与 `zext`，并链接运行返回 1；同形 `digit = digit` 也已通过 stage2/stage3 模板门禁。当前这是把单参数 helper 定义和 `call-logical` 摘要连接起来的自举切片；参数实参只覆盖已知局部整数，命名实参标签必须等于对应 helper 的唯一参数名，实参值必须等于当前局部名，调用目标只覆盖两个同形单参数逻辑布尔 helper，还不是通用调用 ABI、短路控制流、任意实参表达式或多参数函数调用。
- Ez 后端已把真实 lexer helper 的受限参数转发调用链推进到多阶段模板门禁：`const isAlphaNumeric = (code: I32): Bool => { return isAlpha(code = code) || isDigit(code = code); };` 现在要求 Ez emitter、stage2 模板编译器与内嵌 stage3 模板编译器都发射 `isAlpha`、`isDigit`、`isAlphaNumeric` 三个单参数函数，且 `isAlphaNumeric` 内部生成 `call i32 @isAlpha(i32 %code)`、`call i32 @isDigit(i32 %code)`、`or i1` 与 `zext`；同形 `value = value` 也已通过 stage2/stage3 模板门禁。Ez emitter 侧已不再把转发目标固定为 `isAlphaNumeric`，而是通过符号表的顶层名称索引扫描任意命名的 `call-logical` 单参数转发 helper，例如 `isUpper + isNumber -> classifyAlphaNumeric`；stage2/stage3 模板仍保留当前受限源码识别门禁。当前只覆盖同一个单参数向两个同形逻辑布尔 helper 转发，并且逻辑组合只覆盖 `||`，命名实参标签必须等于被调 helper 的唯一参数名，实参值必须等于当前转发函数的唯一参数名；这仍不是通用调用 ABI、短路控制流、任意实参表达式或多参数函数调用。
- Ez 后端已把单参数 helper 的直接转发调用返回推进到多阶段模板门禁：`const isDigit = (code: I32): Bool => { return code >= 48 && code <= 57; }; const classify = (code: I32): Bool => { return isDigit(code = code); };` 现在要求 Ez emitter、stage2 模板编译器与内嵌 stage3 模板编译器都发射 `define i32 @isDigit(i32 %code)`、`define i32 @classify(i32 %code)`、`call i32 @isDigit(i32 %code)` 与 `ret i32 %tmp`；同形 `value = value` 也已通过 stage2/stage3 模板门禁。Ez emitter 侧已不再把目标函数固定为 `classify`，而是通过符号表的顶层名称索引扫描任意命名的单参数同形直接转发 helper，例如 `isHex -> classifyHex`；stage2/stage3 模板仍保留当前受限源码识别门禁，但现在也能处理 caller 先声明、callee helper 后声明的多行同形源码，例如 `classify(value) -> isDigit(value)`，避免该受限路径继续把声明顺序当成语义前提。当前只覆盖单参数目标把自身参数原样转发给一个同形逻辑布尔 helper，命名实参标签必须等于被调 helper 的唯一参数名，实参值必须等于当前函数的唯一参数名；这仍不是通用调用 ABI、任意实参表达式、多参数函数调用、真正摘要驱动的模板路径或独立 emitter 阶段。这里的 emitter 仍表示任意构建 hook context 可调用的产物创建能力。
- Ez 后端已把受限的调用成员比较返回推进到多阶段模板门禁：`const readKind = (value: I32): I32 => { return 2; }; const main = (): Bool => { return readKind(value = 1).kind != symbolMissing; };` 现在要求 Ez emitter、stage2 模板和内嵌 stage3 模板都发射 `define i32 @readKind(i32 %value)`、`call i32 @readKind(i32 1)`、`icmp ne i32 %call, 0`、`zext i1 %cond to i32` 并运行返回 1；同形 `const lookup = 1; return readKind(value = lookup).kind != symbolMissing;` 也会把已知局部整数实参降为 `i32 1`，无参同形调用仍保留零参 ABI。Ez emitter、stage2 模板和内嵌 stage3 模板现在也覆盖 helper 内部参数转发形态：`const hasKind = (value: I32): Bool => { return readKind(value = value).kind != symbolMissing; };` 会发射 `define i32 @hasKind(i32 %value)`、`call i32 @readKind(i32 %value)`、`icmp ne i32 %call, 0` 与 `zext i1 %cond to i32`；analyzer 也会对 `.kind` 包裹的命名实参复用普通调用类型校验，例如 `readKind(value = name).kind` 中 `name: Str` 会报 `call arg type mismatch`，不再绕过参数诊断。parser 现在会按当前函数参数声明类型摘要调用实参，所以 `requireSymbol(result = result, name = name).kind` 会保留 `|I32|Str|` 这类实参类型序列，而不是把所有参数标识符都误标为 `I32`；同时也会在参数转发路径的 `returnCallArgValuesText` 中保留 `|result|name|` 这类实参值序列，在 `main` 内已知局部实参路径中把 `const result = 2; const name = "main"; return requireSymbol(result = result, name = name);` 折叠为 `|2|"main"|`，也能把 `const base = 1; const result = base + 1; const name = "main"; return requireSymbol(result = result, name = name);` 这种受限局部整数表达式别名折叠为 `|2|"main"|`。Ez emitter、stage2 模板和内嵌 stage3 模板现在都能消费这些值序列，覆盖受限 `(I32, Str) -> I32` helper 转发形态和 `main` 局部整数加局部字符串 direct-call 形态：`const hasSymbol = (result: I32, name: Str): Bool => { return requireSymbol(result = result, name = name).kind != symbolMissing; };` 会发射 `define i32 @requireSymbol(i32 %result, i8* %name)`、`define i32 @hasSymbol(i32 %result, i8* %name)` 与 `call i32 @requireSymbol(i32 %result, i8* %name)`，`main` 局部实参形态和局部整数表达式别名实参形态都会发射 `call i32 @requireSymbol(i32 2, i8* %nameArg)`，直接字符串实参形态也能把 `name = "user"` 发射为 `[5 x i8] c"user\00"`，把 `name = ""` 发射为 `[1 x i8] c"\00"`，把受限单个换行转义 `name = "a\nb"` 发射为 `[4 x i8] c"a\0Ab\00"`，把受限单个引号转义 `name = "a\"b"` 发射为 `[4 x i8] c"a\22b\00"`，把受限单个反斜杠转义 `name = "a\\b"` 发射为 `[4 x i8] c"a\5Cb\00"`。当前这是为自举源码中的 `requireSymbol(result = result, name = name).kind != symbolMissing` 摘要铺路的受限发射：单参数整数字面量、已知局部整数、当前 helper 唯一参数命名实参、双参数 `(I32, Str)` 原样转发以及 `main` 内已知局部整数、受限局部整数表达式别名加简单字符串字面量实参都已进入多阶段模板门禁；`.kind` 仍把被调函数的整数返回摘要当作 kind 值，局部表达式实参只覆盖已知整数局部加整数字面量的构建期折叠，字符串 ABI 也只覆盖空字符串、单个 `\n` 转义、单个 `\"` 转义和单个 `\\` 转义的受限简单字符串字面量路径，还不是完整结构体返回、真实字段加载、通用多参数 ABI lowering、通用字符串 ABI、任意转义组合、运行时字符串指针、通用表达式 lowering 或任意实参表达式。这里的 emitter 仍表示任意构建 hook context 可调用的产物创建能力，不是独立 emitter 阶段。
- `bootstrap-check` 现在还会把 stage0 构建 stage1 时生成的 `.ez-artifacts/manifest.tsv` 复制为 `stage1-artifacts-manifest.tsv`，并要求其中包含 stage1 编译器的 IR、object 与 executable 产物记录；同时 bootstrap-check 自己链接 stage2/stage3/stage4 样例时生成的 object/executable 会写入 `bootstrap-artifacts-manifest.tsv`，清单记录 `kind/path/size/sha256` 四列，这把构建时 emitter 产物清单纳入自举验证，而不仅是 IR 样例 manifest。这里的 emitter 是构建上下文在任意 hook 阶段可调用的产物创建能力，不是独立的 emitter 阶段。
- Ez 版 pipeline 已把 transformer 建模为源码到源码的构建 hook：默认 `makeCompileHooks(...)` 仍通过 `defaultTransformerHook(context, sourceText)` 原样返回源码；显式 `makeCompileHooksWithSourceTransform(emitter, transformedSourceText)` 则会让 `transformSourceWithHook(...)` 在分析前返回替换后的源码，随后再进入 `analyzeTopLevel(source = transformedSource)`，并把同一份转换后源码写入 `transform_source.ez`。stage1 smoke 会读取真实 `pipeline.ez` 并断言该语义存在，现在也会检查 `makeCompileHooksWithSourceTransform` 与 `transformSourceWithHook` 两个符号和关键源码形状，避免 stage1 自检只覆盖旧的默认 transformer。Ez 侧运行级 smoke 也已覆盖替换源码会改变最终 IR（例如从 `return 42` 转为 `return 7`），避免 transformer 只停留在“分析结果后处理”或“记录原始源码”的伪能力。Ez 侧运行级 smoke 也已覆盖 `beforeBuild`、`transformSource`、`afterAnalyze`、`afterBuild` 四个 hook context 都能通过 `emitHookTextArtifact(context = ..., ...)` 使用同一个 emitter 创建并读回产物，且 Ez 侧 `emitArtifact` 会追加 `.ez-artifacts/manifest.tsv` 记录 `kind/name/size/sha256` 形状的稳定产物条目，第二列不再写入临时目录绝对路径，减少后续 stage 产物比对的路径非确定性。Ez pipeline 现在通过 `std/crypto` 记录真实 sha256；`pipelineCompileSourceToIrFileWithHooks` 也会在真实编译生命周期中自动发出 `before_build.txt`、`transform_source.ez`、`after_analyze.txt`、`after_build.ll` 四类 hook 产物，并把这些产物写入同一 manifest，避免 hook emitter 只停留在手动调用示例。这里继续明确 emitter 是任意 hook 阶段可调用的产物创建能力，而不是独立阶段；当前 transformer 仍是数据化源码替换，不是完整函数值、插件 ABI、链式 transformer 或基于 AST/IR 的通用转换框架。Python CLI 的 `transform_source(context)` 也已覆盖可修改合并源码并通过 `context["emit"]` 记录输入产物。
- 已确认一个关键瓶颈：Ez parser/analyzer 已能表达部分局部表达式摘要，但 stage1/stage2 内嵌 CLI 模板仍靠 `sscanf`/`strstr` 特例识别源码；虽然 `const base = 7; const result = base + 2; return result;` 与 `return isAlpha() || isDigit();` 已被纳入 stage1、stage2、stage4 门禁并避免退化，下一步仍应重构模板路径，让 stage1 使用 Ez 前端摘要结果驱动 IR 发射，而不是继续堆更多字符串扫描特例。
- stage2 再编译 `ezc.ez` 得到 stage3。
- 比对 stage2/stage3 的规范化 LLVM IR 或对象文件哈希，消除非确定性来源。

**验收**：连续两代产物可重复，且标准测试套件全部通过。

## 首批工程任务

1. 保留 Python 编译器为可信 stage0，不急于删除。
2. 新建 EzLang 前端库前，先补齐 CLI 自举状态命令与文档入口。
3. 将自举编译器限制在语言最小子集内，避免一开始依赖 Flow、复杂泛型或平台 UI 包。
4. 先生成文本 LLVM IR，避免过早实现完整 LLVM binding。
5. 每迁移一个模块，都增加 stage0 编译测试和 stage1 行为对照测试。
6. 已新增 `compiler/tools/bootstrap_template.py` 与 `compiler-ez/templates/main_cli_args.ll`，可无损解码/回写 `compiler-ez/frontend/emitter.ez` 中的 `mainCliArgsTemplate`，并用测试校验 `.ll` 源文件、Ez 内嵌字符串、`@.stage3.compiler.ir` 声明长度三者同步；后续修改内嵌 LLVM 模板时应继续通过该工具回写，避免手工编辑双层转义长字符串引入隐性错误。

## 风险与取舍

- **ANTLR 迁移成本**：完全复刻 ANTLR 语法不现实，建议手写递归下降 parser，并用 golden tests 锁定行为。
- **LLVM 绑定成本**：直接在 EzLang 中绑定 LLVM C API 工作量大，先发射文本 IR 更简单。
- **产物比对非确定性**：对象文件可能含路径、时间戳和符号顺序，优先比对规范化 IR。
- **标准库边界**：C/JS runtime 可以作为外部 ABI 保留；完全自举优先指编译器主体自举，而不是所有平台库都用 EzLang 重写。
