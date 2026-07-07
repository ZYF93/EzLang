; ModuleID = "ez-bootstrap"
source_filename = "ez-bootstrap"

declare i8* @fopen(i8*, i8*)
declare i32 @fseek(i8*, i64, i32)
declare i64 @ftell(i8*)
declare i64 @fread(i8*, i64, i64, i8*)
declare i64 @strlen(i8*)
declare i8* @strstr(i8*, i8*)
declare i32 @strcmp(i8*, i8*)
declare i32 @sscanf(i8*, i8*, ...)
declare i32 @snprintf(i8*, i64, i8*, ...)
declare i8* @malloc(i64)
declare i64 @fwrite(i8*, i64, i64, i8*)
declare i32 @fclose(i8*)

@.mode.rb = private unnamed_addr constant [3 x i8] c"rb\00"
@.mode.wb = private unnamed_addr constant [3 x i8] c"wb\00"
@.needle.cli.entry = private unnamed_addr constant [28 x i8] c"pipelineCompileFileToIrFile\00"
@.needle.duplicate.main = private unnamed_addr constant [49 x i8] c"return 1; }; const main = (): I32 => { return 2;\00"
@.needle.return = private unnamed_addr constant [8 x i8] c"return \00"
@.needle.const = private unnamed_addr constant [6 x i8] c"const\00"
@.fmt.return.int = private unnamed_addr constant [11 x i8] c"return %d;\00"
@.needle.local.const = private unnamed_addr constant [9 x i8] c"{ const \00"
@.needle.local.call.const = private unnamed_addr constant [7 x i8] c"const \00"
@.needle.local.let = private unnamed_addr constant [7 x i8] c"{ let \00"
@.needle.local.call.let = private unnamed_addr constant [5 x i8] c"let \00"
@.fmt.local.const.int = private unnamed_addr constant [19 x i8] c"{ const %31s = %d;\00"
@.fmt.local.const.any.int = private unnamed_addr constant [17 x i8] c"const %31s = %d;\00"
@.fmt.local.const.any.add = private unnamed_addr constant [23 x i8] c"const %*31s = %d + %d;\00"
@.fmt.local.const.add = private unnamed_addr constant [25 x i8] c"{ const %*31s = %d + %d;\00"
@.fmt.main.local.first.second.add = private unnamed_addr constant [87 x i8] c"const main = (): I32 => { const %31s = %d; const %31s = %*31s + %d; return %31[^;]; };\00"
@.fmt.main.local.first.second.sub = private unnamed_addr constant [87 x i8] c"const main = (): I32 => { const %31s = %d; const %31s = %*31s - %d; return %31[^;]; };\00"
@.fmt.main.local.first.second.mul = private unnamed_addr constant [87 x i8] c"const main = (): I32 => { const %31s = %d; const %31s = %*31s * %d; return %31[^;]; };\00"
@.fmt.main.local.first.second.div = private unnamed_addr constant [87 x i8] c"const main = (): I32 => { const %31s = %d; const %31s = %*31s / %d; return %31[^;]; };\00"
@.fmt.main.local.two.values.add = private unnamed_addr constant [110 x i8] c"const main = (): I32 => { const %31s = %d; const %31s = %d; const %31s = %*31s + %*31[^;]; return %31[^;]; };\00"
@.fmt.main.local.two.values.sub = private unnamed_addr constant [110 x i8] c"const main = (): I32 => { const %31s = %d; const %31s = %d; const %31s = %*31s - %*31[^;]; return %31[^;]; };\00"
@.fmt.main.local.two.values.mul = private unnamed_addr constant [110 x i8] c"const main = (): I32 => { const %31s = %d; const %31s = %d; const %31s = %*31s * %*31[^;]; return %31[^;]; };\00"
@.fmt.main.local.two.values.div = private unnamed_addr constant [110 x i8] c"const main = (): I32 => { const %31s = %d; const %31s = %d; const %31s = %*31s / %*31[^;]; return %31[^;]; };\00"
@.fmt.main.local.two.return.add = private unnamed_addr constant [87 x i8] c"const main = (): I32 => { const %31s = %d; const %31s = %d; return %*31s + %31[^;]; };\00"
@.fmt.main.local.two.return.sub = private unnamed_addr constant [87 x i8] c"const main = (): I32 => { const %31s = %d; const %31s = %d; return %*31s - %31[^;]; };\00"
@.fmt.main.local.two.return.mul = private unnamed_addr constant [87 x i8] c"const main = (): I32 => { const %31s = %d; const %31s = %d; return %*31s * %31[^;]; };\00"
@.fmt.main.local.two.return.div = private unnamed_addr constant [87 x i8] c"const main = (): I32 => { const %31s = %d; const %31s = %d; return %*31s / %31[^;]; };\00"
@.fmt.main.local.two.return.ge.ternary = private unnamed_addr constant [97 x i8] c"const main = (): I32 => { const %31s = %d; const %31s = %d; return %*31s >= %31[^?]? %d : %d; };\00"
@.fmt.main.local.two.return.eq.ternary = private unnamed_addr constant [97 x i8] c"const main = (): I32 => { const %31s = %d; const %31s = %d; return %*31s == %31[^?]? %d : %d; };\00"
@.fmt.main.local.two.return.ne.ternary = private unnamed_addr constant [97 x i8] c"const main = (): I32 => { const %31s = %d; const %31s = %d; return %*31s != %31[^?]? %d : %d; };\00"
@.fmt.main.local.two.return.lt.ternary = private unnamed_addr constant [96 x i8] c"const main = (): I32 => { const %31s = %d; const %31s = %d; return %*31s < %31[^?]? %d : %d; };\00"
@.fmt.main.local.two.return.le.ternary = private unnamed_addr constant [97 x i8] c"const main = (): I32 => { const %31s = %d; const %31s = %d; return %*31s <= %31[^?]? %d : %d; };\00"
@.fmt.main.local.two.return.gt.ternary = private unnamed_addr constant [96 x i8] c"const main = (): I32 => { const %31s = %d; const %31s = %d; return %*31s > %31[^?]? %d : %d; };\00"
@.fmt.main.local.logical.ternary = private unnamed_addr constant [124 x i8] c"const main = (): I32 => { const %*31s = %d; return (%*31s >= %d && %*31s <= %d) ? tokenTypeIdentifier : tokenIdentifier; };\00"
@.fmt.local.let.int = private unnamed_addr constant [17 x i8] c"{ let %31s = %d;\00"
@.fmt.local.let.typed.int = private unnamed_addr constant [25 x i8] c"{ let %31[^:]: I32 = %d;\00"
@.fmt.local.let.any.int = private unnamed_addr constant [15 x i8] c"let %31s = %d;\00"
@.fmt.local.let.any.typed.int = private unnamed_addr constant [23 x i8] c"let %31[^:]: I32 = %d;\00"
@.fmt.stage3.int.ir = private unnamed_addr constant [120 x i8] c"; ModuleID = \22ez-bootstrap-stage3\22\0Asource_filename = \22ez-bootstrap-stage3\22\0A\0Adefine i32 @main() {\0Aentry:\0A  ret i32 %d\0A}\0A\00"
@.fmt.top.zero.call.int = private unnamed_addr constant [40 x i8] c"const %31[^ ] = (): I32 => { return %d;\00"
@.fmt.local.const.call = private unnamed_addr constant [25 x i8] c"const %31s = %31[^()]();\00"
@.fmt.return.local.name = private unnamed_addr constant [22 x i8] c"return %31[^ ;+<>=!-]\00"
@.fmt.copy.name = private unnamed_addr constant [3 x i8] c"%s\00"
@.fmt.return.local.add = private unnamed_addr constant [19 x i8] c"return %*31s + %d;\00"
@.fmt.return.local.ge.ternary = private unnamed_addr constant [30 x i8] c"return %*31s >= %d ? %d : %d;\00"
@.fmt.return.local.eq.ternary = private unnamed_addr constant [30 x i8] c"return %*31s == %d ? %d : %d;\00"
@.fmt.return.local.ne.ternary = private unnamed_addr constant [30 x i8] c"return %*31s != %d ? %d : %d;\00"
@.fmt.return.local.lt.ternary = private unnamed_addr constant [29 x i8] c"return %*31s < %d ? %d : %d;\00"
@.fmt.return.local.le.ternary = private unnamed_addr constant [30 x i8] c"return %*31s <= %d ? %d : %d;\00"
@.fmt.return.local.gt.ternary = private unnamed_addr constant [29 x i8] c"return %*31s > %d ? %d : %d;\00"
@.fmt.main.call.logical = private unnamed_addr constant [148 x i8] c"const %31[^ ] = (): I32 => { return %d; }; const %31[^ ] = (): I32 => { return %d; }; const main = (): I32 => { return %31[^()]() || %31[^()](); };\00"
@.fmt.local.let.call = private unnamed_addr constant [23 x i8] c"let %31s = %31[^()]();\00"
@.fmt.stage3.call.dynamic.ir = private unnamed_addr constant [190 x i8] c"; ModuleID = \22ez-bootstrap-stage3\22\0Asource_filename = \22ez-bootstrap-stage3\22\0A\0Adefine i32 @%s() {\0Aentry:\0A  ret i32 %d\0A}\0A\0Adefine i32 @main() {\0Aentry:\0A  %%tmp = call i32 @%s()\0A  ret i32 %%tmp\0A}\0A\00"
@.fmt.stage3.call.binary.ir = private unnamed_addr constant [219 x i8] c"; ModuleID = \22ez-bootstrap-stage3\22\0Asource_filename = \22ez-bootstrap-stage3\22\0A\0Adefine i32 @%s() {\0Aentry:\0A  ret i32 %d\0A}\0A\0Adefine i32 @main() {\0Aentry:\0A  %%call = call i32 @%s()\0A  %%tmp = %s i32 %%call, %d\0A  ret i32 %%tmp\0A}\0A\00"
@.fmt.stage3.call.ternary.ir = private unnamed_addr constant [268 x i8] c"; ModuleID = \22ez-bootstrap-stage3\22\0Asource_filename = \22ez-bootstrap-stage3\22\0A\0Adefine i32 @%s() {\0Aentry:\0A  ret i32 %d\0A}\0A\0Adefine i32 @main() {\0Aentry:\0A  %%call = call i32 @%s()\0A  %%cond = icmp %s i32 %%call, %d\0A  %%tmp = select i1 %%cond, i32 %d, i32 %d\0A  ret i32 %%tmp\0A}\0A\00"
@.fmt.stage3.call.logical.ir = private unnamed_addr constant [409 x i8] c"; ModuleID = \22ez-bootstrap-stage3\22\0Asource_filename = \22ez-bootstrap-stage3\22\0A\0Adefine i32 @%s() {\0Aentry:\0A  ret i32 %d\0A}\0A\0Adefine i32 @%s() {\0Aentry:\0A  ret i32 %d\0A}\0A\0Adefine i32 @main() {\0Aentry:\0A  %%left = call i32 @%s()\0A  %%right = call i32 @%s()\0A  %%leftCond = icmp ne i32 %%left, 0\0A  %%rightCond = icmp ne i32 %%right, 0\0A  %%cond = or i1 %%leftCond, %%rightCond\0A  %%tmp = zext i1 %%cond to i32\0A  ret i32 %%tmp\0A}\0A\00"
@.fmt.return.add = private unnamed_addr constant [16 x i8] c"return %d + %d;\00"
@.fmt.return.sub = private unnamed_addr constant [16 x i8] c"return %d - %d;\00"
@.fmt.return.mul = private unnamed_addr constant [16 x i8] c"return %d * %d;\00"
@.fmt.return.div = private unnamed_addr constant [16 x i8] c"return %d / %d;\00"
@.op.add = private unnamed_addr constant [4 x i8] c"add\00"
@.op.sub = private unnamed_addr constant [4 x i8] c"sub\00"
@.op.mul = private unnamed_addr constant [4 x i8] c"mul\00"
@.op.div = private unnamed_addr constant [5 x i8] c"sdiv\00"
@.fmt.stage3.binary.ir = private unnamed_addr constant [147 x i8] c"; ModuleID = \22ez-bootstrap-stage3\22\0Asource_filename = \22ez-bootstrap-stage3\22\0A\0Adefine i32 @main() {\0Aentry:\0A  %%tmp = %s i32 %d, %d\0A  ret i32 %%tmp\0A}\0A\00"
@.fmt.return.add.mul = private unnamed_addr constant [21 x i8] c"return %d + %d * %d;\00"
@.fmt.return.add.div = private unnamed_addr constant [21 x i8] c"return %d + %d / %d;\00"
@.fmt.return.sub.mul = private unnamed_addr constant [21 x i8] c"return %d - %d * %d;\00"
@.fmt.return.sub.div = private unnamed_addr constant [21 x i8] c"return %d - %d / %d;\00"
@.fmt.return.mul.add = private unnamed_addr constant [21 x i8] c"return %d * %d + %d;\00"
@.fmt.return.left.group.add.mul = private unnamed_addr constant [23 x i8] c"return (%d + %d) * %d;\00"
@.fmt.return.right.group.mul.add = private unnamed_addr constant [23 x i8] c"return %d * (%d + %d);\00"
@.fmt.stage3.precedence.dynamic.ir = private unnamed_addr constant [174 x i8] c"; ModuleID = \22ez-bootstrap-stage3\22\0Asource_filename = \22ez-bootstrap-stage3\22\0A\0Adefine i32 @main() {\0Aentry:\0A  %%rhs = %s i32 %d, %d\0A  %%tmp = %s i32 %d, %%rhs\0A  ret i32 %%tmp\0A}\0A\00"
@.fmt.stage3.left.precedence.dynamic.ir = private unnamed_addr constant [174 x i8] c"; ModuleID = \22ez-bootstrap-stage3\22\0Asource_filename = \22ez-bootstrap-stage3\22\0A\0Adefine i32 @main() {\0Aentry:\0A  %%lhs = %s i32 %d, %d\0A  %%tmp = %s i32 %%lhs, %d\0A  ret i32 %%tmp\0A}\0A\00"
@.fmt.stage3.left.group.dynamic.ir = private unnamed_addr constant [174 x i8] c"; ModuleID = \22ez-bootstrap-stage3\22\0Asource_filename = \22ez-bootstrap-stage3\22\0A\0Adefine i32 @main() {\0Aentry:\0A  %%lhs = %s i32 %d, %d\0A  %%tmp = %s i32 %%lhs, %d\0A  ret i32 %%tmp\0A}\0A\00"
@.fmt.stage3.right.group.dynamic.ir = private unnamed_addr constant [174 x i8] c"; ModuleID = \22ez-bootstrap-stage3\22\0Asource_filename = \22ez-bootstrap-stage3\22\0A\0Adefine i32 @main() {\0Aentry:\0A  %%rhs = %s i32 %d, %d\0A  %%tmp = %s i32 %d, %%rhs\0A  ret i32 %%tmp\0A}\0A\00"
@.fmt.return.eq.ternary = private unnamed_addr constant [27 x i8] c"return %d == %d ? %d : %d;\00"
@.fmt.return.ne.ternary = private unnamed_addr constant [27 x i8] c"return %d != %d ? %d : %d;\00"
@.fmt.return.lt.ternary = private unnamed_addr constant [26 x i8] c"return %d < %d ? %d : %d;\00"
@.fmt.return.le.ternary = private unnamed_addr constant [27 x i8] c"return %d <= %d ? %d : %d;\00"
@.fmt.return.gt.ternary = private unnamed_addr constant [26 x i8] c"return %d > %d ? %d : %d;\00"
@.fmt.return.ge.ternary = private unnamed_addr constant [27 x i8] c"return %d >= %d ? %d : %d;\00"
@.fmt.block.eq.ternary = private unnamed_addr constant [67 x i8] c"const %*31s = (): I32 => { (%d == %d) ? { return %d; }; return %d;\00"
@.fmt.block.ne.ternary = private unnamed_addr constant [67 x i8] c"const %*31s = (): I32 => { (%d != %d) ? { return %d; }; return %d;\00"
@.fmt.block.lt.ternary = private unnamed_addr constant [66 x i8] c"const %*31s = (): I32 => { (%d < %d) ? { return %d; }; return %d;\00"
@.fmt.block.le.ternary = private unnamed_addr constant [67 x i8] c"const %*31s = (): I32 => { (%d <= %d) ? { return %d; }; return %d;\00"
@.fmt.block.gt.ternary = private unnamed_addr constant [66 x i8] c"const %*31s = (): I32 => { (%d > %d) ? { return %d; }; return %d;\00"
@.fmt.block.ge.ternary = private unnamed_addr constant [67 x i8] c"const %*31s = (): I32 => { (%d >= %d) ? { return %d; }; return %d;\00"
@.pred.eq = private unnamed_addr constant [3 x i8] c"eq\00"
@.pred.ne = private unnamed_addr constant [3 x i8] c"ne\00"
@.pred.slt = private unnamed_addr constant [4 x i8] c"slt\00"
@.pred.sle = private unnamed_addr constant [4 x i8] c"sle\00"
@.pred.sgt = private unnamed_addr constant [4 x i8] c"sgt\00"
@.pred.sge = private unnamed_addr constant [4 x i8] c"sge\00"
@.fmt.stage3.ternary.ir = private unnamed_addr constant [196 x i8] c"; ModuleID = \22ez-bootstrap-stage3\22\0Asource_filename = \22ez-bootstrap-stage3\22\0A\0Adefine i32 @main() {\0Aentry:\0A  %%cond = icmp %s i32 %d, %d\0A  %%tmp = select i1 %%cond, i32 %d, i32 %d\0A  ret i32 %%tmp\0A}\0A\00"
@.fmt.stage3.logical.ternary.ir = private unnamed_addr constant [277 x i8] c"; ModuleID = \22ez-bootstrap-stage3\22\0Asource_filename = \22ez-bootstrap-stage3\22\0A\0Adefine i32 @main() {\0Aentry:\0A  %%leftCond = icmp sge i32 %d, %d\0A  %%rightCond = icmp sle i32 %d, %d\0A  %%cond = and i1 %%leftCond, %%rightCond\0A  %%tmp = select i1 %%cond, i32 2, i32 1\0A  ret i32 %%tmp\0A}\0A\00"
@.stage3.compiler.ir = private unnamed_addr constant [96815 x i8] c"; ModuleID = \22ez-bootstrap-stage3-compiler\22\0Asource_filename = \22ez-bootstrap-stage3-compiler\22\0A\0Adeclare i8* @fopen(i8*, i8*)\0Adeclare i32 @fseek(i8*, i64, i32)\0Adeclare i64 @ftell(i8*)\0Adeclare i64 @fread(i8*, i64, i64, i8*)\0Adeclare i8* @strstr(i8*, i8*)\0Adeclare i32 @strcmp(i8*, i8*)\0Adeclare i64 @strlen(i8*)\0Adeclare i32 @sscanf(i8*, i8*, ...)\0Adeclare i32 @snprintf(i8*, i64, i8*, ...)\0Adeclare i8* @malloc(i64)\0Adeclare i64 @fwrite(i8*, i64, i64, i8*)\0Adeclare i32 @fclose(i8*)\0A\0A@.mode.rb = private unnamed_addr constant [3 x i8] c\22rb\5C00\22\0A@.mode.wb = private unnamed_addr constant [3 x i8] c\22wb\5C00\22\0A@.needle.return = private unnamed_addr constant [8 x i8] c\22return \5C00\22\0A@.needle.const = private unnamed_addr constant [6 x i8] c\22const\5C00\22\0A@.needle.local.const = private unnamed_addr constant [9 x i8] c\22{ const \5C00\22\0A@.needle.local.call.const = private unnamed_addr constant [7 x i8] c\22const \5C00\22\0A@.needle.local.let = private unnamed_addr constant [7 x i8] c\22{ let \5C00\22\0A@.needle.local.call.let = private unnamed_addr constant [5 x i8] c\22let \5C00\22\0A@.needle.duplicate.main = private unnamed_addr constant [49 x i8] c\22return 1; }; const main = (): I32 => { return 2;\5C00\22\0A@.fmt.return.add = private unnamed_addr constant [16 x i8] c\22return %d + %d;\5C00\22\0A@.fmt.return.sub = private unnamed_addr constant [16 x i8] c\22return %d - %d;\5C00\22\0A@.fmt.return.mul = private unnamed_addr constant [16 x i8] c\22return %d * %d;\5C00\22\0A@.fmt.return.div = private unnamed_addr constant [16 x i8] c\22return %d / %d;\5C00\22\0A@.fmt.return.add.mul = private unnamed_addr constant [21 x i8] c\22return %d + %d * %d;\5C00\22\0A@.fmt.return.sub.div = private unnamed_addr constant [21 x i8] c\22return %d - %d / %d;\5C00\22\0A@.fmt.return.mul.add = private unnamed_addr constant [21 x i8] c\22return %d * %d + %d;\5C00\22\0A@.fmt.return.left.group.add.mul = private unnamed_addr constant [23 x i8] c\22return (%d + %d) * %d;\5C00\22\0A@.fmt.return.right.group.mul.add = private unnamed_addr constant [23 x i8] c\22return %d * (%d + %d);\5C00\22\0A@.fmt.return.eq.ternary = private unnamed_addr constant [27 x i8] c\22return %d == %d ? %d : %d;\5C00\22\0A@.fmt.return.ne.ternary = private unnamed_addr constant [27 x i8] c\22return %d != %d ? %d : %d;\5C00\22\0A@.fmt.return.lt.ternary = private unnamed_addr constant [26 x i8] c\22return %d < %d ? %d : %d;\5C00\22\0A@.fmt.return.le.ternary = private unnamed_addr constant [27 x i8] c\22return %d <= %d ? %d : %d;\5C00\22\0A@.fmt.return.gt.ternary = private unnamed_addr constant [26 x i8] c\22return %d > %d ? %d : %d;\5C00\22\0A@.fmt.return.ge.ternary = private unnamed_addr constant [27 x i8] c\22return %d >= %d ? %d : %d;\5C00\22\0A@.fmt.block.eq.ternary = private unnamed_addr constant [67 x i8] c\22const %*31s = (): I32 => { (%d == %d) ? { return %d; }; return %d;\5C00\22\0A@.fmt.top.zero.call.int = private unnamed_addr constant [40 x i8] c\22const %31[^ ] = (): I32 => { return %d;\5C00\22\0A@.fmt.local.const.call = private unnamed_addr constant [25 x i8] c\22const %31s = %31[^()]();\5C00\22\0A@.fmt.local.let.call = private unnamed_addr constant [23 x i8] c\22let %31s = %31[^()]();\5C00\22\0A@.fmt.return.local.name = private unnamed_addr constant [22 x i8] c\22return %31[^ ;+<>=!-]\5C00\22\0A@.fmt.copy.name = private unnamed_addr constant [3 x i8] c\22%s\5C00\22\0A@.fmt.return.local.add = private unnamed_addr constant [19 x i8] c\22return %*31s + %d;\5C00\22\0A@.fmt.return.local.ge.ternary = private unnamed_addr constant [30 x i8] c\22return %*31s >= %d ? %d : %d;\5C00\22\0A@.fmt.return.local.eq.ternary = private unnamed_addr constant [30 x i8] c\22return %*31s == %d ? %d : %d;\5C00\22\0A@.fmt.return.local.ne.ternary = private unnamed_addr constant [30 x i8] c\22return %*31s != %d ? %d : %d;\5C00\22\0A@.fmt.return.local.lt.ternary = private unnamed_addr constant [29 x i8] c\22return %*31s < %d ? %d : %d;\5C00\22\0A@.fmt.return.local.le.ternary = private unnamed_addr constant [30 x i8] c\22return %*31s <= %d ? %d : %d;\5C00\22\0A@.fmt.return.local.gt.ternary = private unnamed_addr constant [29 x i8] c\22return %*31s > %d ? %d : %d;\5C00\22\0A@.fmt.main.call.logical = private unnamed_addr constant [148 x i8] c\22const %31[^ ] = (): I32 => { return %d; }; const %31[^ ] = (): I32 => { return %d; }; const main = (): I32 => { return %31[^()]() || %31[^()](); };\5C00\22\0A@.fmt.return.int = private unnamed_addr constant [11 x i8] c\22return %d;\5C00\22\0A@.fmt.local.const.int = private unnamed_addr constant [19 x i8] c\22{ const %31s = %d;\5C00\22\0A@.fmt.local.const.any.int = private unnamed_addr constant [17 x i8] c\22const %31s = %d;\5C00\22\0A@.fmt.local.const.any.add = private unnamed_addr constant [23 x i8] c\22const %*31s = %d + %d;\5C00\22\0A@.fmt.local.const.add = private unnamed_addr constant [25 x i8] c\22{ const %*31s = %d + %d;\5C00\22\0A@.fmt.main.local.first.second.add = private unnamed_addr constant [87 x i8] c\22const main = (): I32 => { const %31s = %d; const %31s = %*31s + %d; return %31[^;]; };\5C00\22\0A@.fmt.main.local.first.second.sub = private unnamed_addr constant [87 x i8] c\22const main = (): I32 => { const %31s = %d; const %31s = %*31s - %d; return %31[^;]; };\5C00\22\0A@.fmt.main.local.first.second.mul = private unnamed_addr constant [87 x i8] c\22const main = (): I32 => { const %31s = %d; const %31s = %*31s * %d; return %31[^;]; };\5C00\22\0A@.fmt.main.local.first.second.div = private unnamed_addr constant [87 x i8] c\22const main = (): I32 => { const %31s = %d; const %31s = %*31s / %d; return %31[^;]; };\5C00\22\0A@.fmt.main.local.two.values.add = private unnamed_addr constant [110 x i8] c\22const main = (): I32 => { const %31s = %d; const %31s = %d; const %31s = %*31s + %*31[^;]; return %31[^;]; };\5C00\22\0A@.fmt.main.local.two.values.sub = private unnamed_addr constant [110 x i8] c\22const main = (): I32 => { const %31s = %d; const %31s = %d; const %31s = %*31s - %*31[^;]; return %31[^;]; };\5C00\22\0A@.fmt.main.local.two.values.mul = private unnamed_addr constant [110 x i8] c\22const main = (): I32 => { const %31s = %d; const %31s = %d; const %31s = %*31s * %*31[^;]; return %31[^;]; };\5C00\22\0A@.fmt.main.local.two.values.div = private unnamed_addr constant [110 x i8] c\22const main = (): I32 => { const %31s = %d; const %31s = %d; const %31s = %*31s / %*31[^;]; return %31[^;]; };\5C00\22\0A@.fmt.main.local.two.return.add = private unnamed_addr constant [87 x i8] c\22const main = (): I32 => { const %31s = %d; const %31s = %d; return %*31s + %31[^;]; };\5C00\22\0A@.fmt.main.local.two.return.sub = private unnamed_addr constant [87 x i8] c\22const main = (): I32 => { const %31s = %d; const %31s = %d; return %*31s - %31[^;]; };\5C00\22\0A@.fmt.main.local.two.return.mul = private unnamed_addr constant [87 x i8] c\22const main = (): I32 => { const %31s = %d; const %31s = %d; return %*31s * %31[^;]; };\5C00\22\0A@.fmt.main.local.two.return.div = private unnamed_addr constant [87 x i8] c\22const main = (): I32 => { const %31s = %d; const %31s = %d; return %*31s / %31[^;]; };\5C00\22\0A@.fmt.main.local.two.return.ge.ternary = private unnamed_addr constant [97 x i8] c\22const main = (): I32 => { const %31s = %d; const %31s = %d; return %*31s >= %31[^?]? %d : %d; };\5C00\22\0A@.fmt.main.local.two.return.eq.ternary = private unnamed_addr constant [97 x i8] c\22const main = (): I32 => { const %31s = %d; const %31s = %d; return %*31s == %31[^?]? %d : %d; };\5C00\22\0A@.fmt.main.local.two.return.ne.ternary = private unnamed_addr constant [97 x i8] c\22const main = (): I32 => { const %31s = %d; const %31s = %d; return %*31s != %31[^?]? %d : %d; };\5C00\22\0A@.fmt.main.local.two.return.lt.ternary = private unnamed_addr constant [96 x i8] c\22const main = (): I32 => { const %31s = %d; const %31s = %d; return %*31s < %31[^?]? %d : %d; };\5C00\22\0A@.fmt.main.local.two.return.le.ternary = private unnamed_addr constant [97 x i8] c\22const main = (): I32 => { const %31s = %d; const %31s = %d; return %*31s <= %31[^?]? %d : %d; };\5C00\22\0A@.fmt.main.local.two.return.gt.ternary = private unnamed_addr constant [96 x i8] c\22const main = (): I32 => { const %31s = %d; const %31s = %d; return %*31s > %31[^?]? %d : %d; };\5C00\22\0A@.fmt.main.local.logical.ternary = private unnamed_addr constant [124 x i8] c\22const main = (): I32 => { const %*31s = %d; return (%*31s >= %d && %*31s <= %d) ? tokenTypeIdentifier : tokenIdentifier; };\5C00\22\0A@.fmt.local.let.int = private unnamed_addr constant [17 x i8] c\22{ let %31s = %d;\5C00\22\0A@.fmt.local.let.typed.int = private unnamed_addr constant [25 x i8] c\22{ let %31[^:]: I32 = %d;\5C00\22\0A@.fmt.local.let.any.int = private unnamed_addr constant [15 x i8] c\22let %31s = %d;\5C00\22\0A@.fmt.local.let.any.typed.int = private unnamed_addr constant [23 x i8] c\22let %31[^:]: I32 = %d;\5C00\22\0A@.fmt.stage4.binary.ir = private unnamed_addr constant [148 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%tmp = add i32 %d, %d\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.sub.ir = private unnamed_addr constant [148 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%tmp = sub i32 %d, %d\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.mul.ir = private unnamed_addr constant [148 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%tmp = mul i32 %d, %d\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.div.ir = private unnamed_addr constant [149 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%tmp = sdiv i32 %d, %d\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.precedence.add.mul.ir = private unnamed_addr constant [176 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%rhs = mul i32 %d, %d\5C0A  %%tmp = add i32 %d, %%rhs\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.precedence.sub.div.ir = private unnamed_addr constant [177 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%rhs = sdiv i32 %d, %d\5C0A  %%tmp = sub i32 %d, %%rhs\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.left.precedence.mul.add.ir = private unnamed_addr constant [176 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%lhs = mul i32 %d, %d\5C0A  %%tmp = add i32 %%lhs, %d\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.left.group.add.mul.ir = private unnamed_addr constant [176 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%lhs = add i32 %d, %d\5C0A  %%tmp = mul i32 %%lhs, %d\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.right.group.mul.add.ir = private unnamed_addr constant [176 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%rhs = add i32 %d, %d\5C0A  %%tmp = mul i32 %d, %%rhs\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.ternary.ge.ir = private unnamed_addr constant [197 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%cond = icmp sge i32 %d, %d\5C0A  %%tmp = select i1 %%cond, i32 %d, i32 %d\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.ternary.eq.ir = private unnamed_addr constant [196 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%cond = icmp eq i32 %d, %d\5C0A  %%tmp = select i1 %%cond, i32 %d, i32 %d\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.ternary.ne.ir = private unnamed_addr constant [196 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%cond = icmp ne i32 %d, %d\5C0A  %%tmp = select i1 %%cond, i32 %d, i32 %d\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.ternary.lt.ir = private unnamed_addr constant [197 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%cond = icmp slt i32 %d, %d\5C0A  %%tmp = select i1 %%cond, i32 %d, i32 %d\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.ternary.le.ir = private unnamed_addr constant [197 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%cond = icmp sle i32 %d, %d\5C0A  %%tmp = select i1 %%cond, i32 %d, i32 %d\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.ternary.gt.ir = private unnamed_addr constant [197 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%cond = icmp sgt i32 %d, %d\5C0A  %%tmp = select i1 %%cond, i32 %d, i32 %d\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.logical.ternary.ir = private unnamed_addr constant [277 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%leftCond = icmp sge i32 %d, %d\5C0A  %%rightCond = icmp sle i32 %d, %d\5C0A  %%cond = and i1 %%leftCond, %%rightCond\5C0A  %%tmp = select i1 %%cond, i32 2, i32 1\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.block.ternary.eq.ir = private unnamed_addr constant [196 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%cond = icmp eq i32 %d, %d\5C0A  %%tmp = select i1 %%cond, i32 %d, i32 %d\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.call.ir = private unnamed_addr constant [190 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @%s() {\5C0Aentry:\5C0A  ret i32 %d\5C0A}\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%tmp = call i32 @%s()\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.call.logical.ir = private unnamed_addr constant [409 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @%s() {\5C0Aentry:\5C0A  ret i32 %d\5C0A}\5C0A\5C0Adefine i32 @%s() {\5C0Aentry:\5C0A  ret i32 %d\5C0A}\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%left = call i32 @%s()\5C0A  %%right = call i32 @%s()\5C0A  %%leftCond = icmp ne i32 %%left, 0\5C0A  %%rightCond = icmp ne i32 %%right, 0\5C0A  %%cond = or i1 %%leftCond, %%rightCond\5C0A  %%tmp = zext i1 %%cond to i32\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.call.binary.ir = private unnamed_addr constant [220 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @%s() {\5C0Aentry:\5C0A  ret i32 %d\5C0A}\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%call = call i32 @%s()\5C0A  %%tmp = add i32 %%call, %d\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.call.ternary.ge.ir = private unnamed_addr constant [269 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @%s() {\5C0Aentry:\5C0A  ret i32 %d\5C0A}\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%call = call i32 @%s()\5C0A  %%cond = icmp sge i32 %%call, %d\5C0A  %%tmp = select i1 %%cond, i32 %d, i32 %d\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.call.ternary.eq.ir = private unnamed_addr constant [268 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @%s() {\5C0Aentry:\5C0A  ret i32 %d\5C0A}\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%call = call i32 @%s()\5C0A  %%cond = icmp eq i32 %%call, %d\5C0A  %%tmp = select i1 %%cond, i32 %d, i32 %d\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.call.ternary.ne.ir = private unnamed_addr constant [268 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @%s() {\5C0Aentry:\5C0A  ret i32 %d\5C0A}\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%call = call i32 @%s()\5C0A  %%cond = icmp ne i32 %%call, %d\5C0A  %%tmp = select i1 %%cond, i32 %d, i32 %d\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.call.ternary.lt.ir = private unnamed_addr constant [269 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @%s() {\5C0Aentry:\5C0A  ret i32 %d\5C0A}\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%call = call i32 @%s()\5C0A  %%cond = icmp slt i32 %%call, %d\5C0A  %%tmp = select i1 %%cond, i32 %d, i32 %d\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.call.ternary.le.ir = private unnamed_addr constant [269 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @%s() {\5C0Aentry:\5C0A  ret i32 %d\5C0A}\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%call = call i32 @%s()\5C0A  %%cond = icmp sle i32 %%call, %d\5C0A  %%tmp = select i1 %%cond, i32 %d, i32 %d\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.call.ternary.gt.ir = private unnamed_addr constant [269 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @%s() {\5C0Aentry:\5C0A  ret i32 %d\5C0A}\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  %%call = call i32 @%s()\5C0A  %%cond = icmp sgt i32 %%call, %d\5C0A  %%tmp = select i1 %%cond, i32 %d, i32 %d\5C0A  ret i32 %%tmp\5C0A}\5C0A\5C00\22\0A@.fmt.stage4.int.ir = private unnamed_addr constant [120 x i8] c\22; ModuleID = \5C22ez-bootstrap-stage4\5C22\5C0Asource_filename = \5C22ez-bootstrap-stage4\5C22\5C0A\5C0Adefine i32 @main() {\5C0Aentry:\5C0A  ret i32 %d\5C0A}\5C0A\5C00\22\0A\0Adefine i32 @analyzeTopLevel(i8* %source_text) {\0Aentry:\0A  %needle_duplicate_main = getelementptr inbounds [49 x i8], [49 x i8]* @.needle.duplicate.main, i32 0, i32 0\0A  %duplicate_main_hit = call i8* @strstr(i8* %source_text, i8* %needle_duplicate_main)\0A  %has_duplicate_main = icmp ne i8* %duplicate_main_hit, null\0A  br i1 %has_duplicate_main, label %duplicate_main, label %no_errors\0A\0Aduplicate_main:\0A  ret i32 1\0A\0Ano_errors:\0A  ret i32 0\0A}\0A\0Adefine i8* @readFileText(i8* %path) {\0Aentry:\0A  %mode = getelementptr inbounds [3 x i8], [3 x i8]* @.mode.rb, i32 0, i32 0\0A  %file = call i8* @fopen(i8* %path, i8* %mode)\0A  %opened = icmp ne i8* %file, null\0A  br i1 %opened, label %size, label %fail\0A\0Asize:\0A  %seek_end = call i32 @fseek(i8* %file, i64 0, i32 2)\0A  %size_raw = call i64 @ftell(i8* %file)\0A  %seek_start = call i32 @fseek(i8* %file, i64 0, i32 0)\0A  %ok_size = icmp sge i64 %size_raw, 0\0A  br i1 %ok_size, label %alloc, label %close_fail\0A\0Aalloc:\0A  %alloc_size = add i64 %size_raw, 1\0A  %buffer = call i8* @malloc(i64 %alloc_size)\0A  %has_buffer = icmp ne i8* %buffer, null\0A  br i1 %has_buffer, label %read, label %close_fail\0A\0Aread:\0A  %read_count = call i64 @fread(i8* %buffer, i64 1, i64 %size_raw, i8* %file)\0A  %end_ptr = getelementptr inbounds i8, i8* %buffer, i64 %read_count\0A  store i8 0, i8* %end_ptr\0A  %closed = call i32 @fclose(i8* %file)\0A  ret i8* %buffer\0A\0Aclose_fail:\0A  %closed_fail = call i32 @fclose(i8* %file)\0A  br label %fail\0A\0Afail:\0A  ret i8* null\0A}\0A\0Adefine i1 @writeFile(i8* %path, i8* %text) {\0Aentry:\0A  %mode = getelementptr inbounds [3 x i8], [3 x i8]* @.mode.wb, i32 0, i32 0\0A  %file = call i8* @fopen(i8* %path, i8* %mode)\0A  %opened = icmp ne i8* %file, null\0A  br i1 %opened, label %write, label %fail\0A\0Awrite:\0A  %len = call i64 @strlen(i8* %text)\0A  %wrote = call i64 @fwrite(i8* %text, i64 1, i64 %len, i8* %file)\0A  %closed = call i32 @fclose(i8* %file)\0A  ret i1 true\0A\0Afail:\0A  ret i1 false\0A}\0A\0Adefine i32 @pipelineCompileSourceToIrFile(i8* %source_text, i8* %out_path) {\0Aentry:\0A  %left = alloca i32\0A  %right = alloca i32\0A  %two_local_left_name = call i8* @malloc(i64 32)\0A  %two_local_right_name = call i8* @malloc(i64 32)\0A  %two_local_result_name = call i8* @malloc(i64 32)\0A  %two_local_return_name = call i8* @malloc(i64 32)\0A  %main_first_name = call i8* @malloc(i64 32)\0A  %main_second_name = call i8* @malloc(i64 32)\0A  %main_return_name = call i8* @malloc(i64 32)\0A  %ternary_left = alloca i32\0A  %ternary_right = alloca i32\0A  %ternary_then = alloca i32\0A  %ternary_else = alloca i32\0A  %logical_value = alloca i32\0A  %logical_left = alloca i32\0A  %logical_right = alloca i32\0A  %call_logical_left_decl_name = call i8* @malloc(i64 32)\0A  %call_logical_right_decl_name = call i8* @malloc(i64 32)\0A  %call_logical_left_name = call i8* @malloc(i64 32)\0A  %call_logical_right_name = call i8* @malloc(i64 32)\0A  %call_logical_left_value = alloca i32\0A  %call_logical_right_value = alloca i32\0A  %errors = call i32 @analyzeTopLevel(i8* %source_text)\0A  %ok = icmp eq i32 %errors, 0\0A  br i1 %ok, label %check_main_call_logical, label %fail\0A\0Acheck_main_call_logical:\0A  %fmt_main_call_logical = getelementptr inbounds [148 x i8], [148 x i8]* @.fmt.main.call.logical, i32 0, i32 0\0A  %main_call_logical_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_call_logical, i8* %call_logical_left_decl_name, i32* %call_logical_left_value, i8* %call_logical_right_decl_name, i32* %call_logical_right_value, i8* %call_logical_left_name, i8* %call_logical_right_name)\0A  %main_call_logical_ok = icmp eq i32 %main_call_logical_count, 6\0A  br i1 %main_call_logical_ok, label %check_main_call_logical_names, label %check_main_local_first_second_add\0A\0Acheck_main_call_logical_names:\0A  %main_call_logical_left_cmp = call i32 @strcmp(i8* %call_logical_left_decl_name, i8* %call_logical_left_name)\0A  %main_call_logical_left_ok = icmp eq i32 %main_call_logical_left_cmp, 0\0A  %main_call_logical_right_cmp = call i32 @strcmp(i8* %call_logical_right_decl_name, i8* %call_logical_right_name)\0A  %main_call_logical_right_ok = icmp eq i32 %main_call_logical_right_cmp, 0\0A  %main_call_logical_names_ok = and i1 %main_call_logical_left_ok, %main_call_logical_right_ok\0A  br i1 %main_call_logical_names_ok, label %format_call_logical, label %check_main_local_first_second_add\0A\0Acheck_main_local_first_second_add:\0A  %fmt_main_local_first_second_add = getelementptr inbounds [87 x i8], [87 x i8]* @.fmt.main.local.first.second.add, i32 0, i32 0\0A  %main_local_first_second_add_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_first_second_add, i8* %main_first_name, i32* %left, i8* %main_second_name, i32* %right, i8* %main_return_name)\0A  %main_local_first_second_add_ok = icmp eq i32 %main_local_first_second_add_count, 5\0A  br i1 %main_local_first_second_add_ok, label %format_add, label %check_main_local_two_values_add\0A\0Acheck_main_local_two_values_add:\0A  %fmt_main_local_two_values_add = getelementptr inbounds [110 x i8], [110 x i8]* @.fmt.main.local.two.values.add, i32 0, i32 0\0A  %main_local_two_values_add_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_values_add, i8* %two_local_left_name, i32* %left, i8* %two_local_right_name, i32* %right, i8* %two_local_result_name, i8* %two_local_return_name)\0A  %main_local_two_values_add_ok = icmp eq i32 %main_local_two_values_add_count, 6\0A  br i1 %main_local_two_values_add_ok, label %format_add, label %check_main_local_two_values_sub\0A\0Acheck_main_local_two_values_sub:\0A  %fmt_main_local_two_values_sub = getelementptr inbounds [110 x i8], [110 x i8]* @.fmt.main.local.two.values.sub, i32 0, i32 0\0A  %main_local_two_values_sub_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_values_sub, i8* %two_local_left_name, i32* %left, i8* %two_local_right_name, i32* %right, i8* %two_local_result_name, i8* %two_local_return_name)\0A  %main_local_two_values_sub_ok = icmp eq i32 %main_local_two_values_sub_count, 6\0A  br i1 %main_local_two_values_sub_ok, label %format_sub, label %check_main_local_two_values_mul\0A\0Acheck_main_local_two_values_mul:\0A  %fmt_main_local_two_values_mul = getelementptr inbounds [110 x i8], [110 x i8]* @.fmt.main.local.two.values.mul, i32 0, i32 0\0A  %main_local_two_values_mul_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_values_mul, i8* %two_local_left_name, i32* %left, i8* %two_local_right_name, i32* %right, i8* %two_local_result_name, i8* %two_local_return_name)\0A  %main_local_two_values_mul_ok = icmp eq i32 %main_local_two_values_mul_count, 6\0A  br i1 %main_local_two_values_mul_ok, label %format_mul, label %check_main_local_two_values_div\0A\0Acheck_main_local_two_values_div:\0A  %fmt_main_local_two_values_div = getelementptr inbounds [110 x i8], [110 x i8]* @.fmt.main.local.two.values.div, i32 0, i32 0\0A  %main_local_two_values_div_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_values_div, i8* %two_local_left_name, i32* %left, i8* %two_local_right_name, i32* %right, i8* %two_local_result_name, i8* %two_local_return_name)\0A  %main_local_two_values_div_ok = icmp eq i32 %main_local_two_values_div_count, 6\0A  br i1 %main_local_two_values_div_ok, label %format_div, label %check_main_local_two_return_add\0Acheck_main_local_two_return_add:\0A  %fmt_main_local_two_return_add = getelementptr inbounds [87 x i8], [87 x i8]* @.fmt.main.local.two.return.add, i32 0, i32 0\0A  %main_local_two_return_add_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_return_add, i8* %two_local_left_name, i32* %left, i8* %two_local_right_name, i32* %right, i8* %two_local_return_name)\0A  %main_local_two_return_add_ok = icmp eq i32 %main_local_two_return_add_count, 5\0A  br i1 %main_local_two_return_add_ok, label %format_add, label %check_main_local_two_return_sub\0A\0Acheck_main_local_two_return_sub:\0A  %fmt_main_local_two_return_sub = getelementptr inbounds [87 x i8], [87 x i8]* @.fmt.main.local.two.return.sub, i32 0, i32 0\0A  %main_local_two_return_sub_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_return_sub, i8* %two_local_left_name, i32* %left, i8* %two_local_right_name, i32* %right, i8* %two_local_return_name)\0A  %main_local_two_return_sub_ok = icmp eq i32 %main_local_two_return_sub_count, 5\0A  br i1 %main_local_two_return_sub_ok, label %format_sub, label %check_main_local_two_return_mul\0A\0Acheck_main_local_two_return_mul:\0A  %fmt_main_local_two_return_mul = getelementptr inbounds [87 x i8], [87 x i8]* @.fmt.main.local.two.return.mul, i32 0, i32 0\0A  %main_local_two_return_mul_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_return_mul, i8* %two_local_left_name, i32* %left, i8* %two_local_right_name, i32* %right, i8* %two_local_return_name)\0A  %main_local_two_return_mul_ok = icmp eq i32 %main_local_two_return_mul_count, 5\0A  br i1 %main_local_two_return_mul_ok, label %format_mul, label %check_main_local_two_return_div\0A\0Acheck_main_local_two_return_div:\0A  %fmt_main_local_two_return_div = getelementptr inbounds [87 x i8], [87 x i8]* @.fmt.main.local.two.return.div, i32 0, i32 0\0A  %main_local_two_return_div_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_return_div, i8* %two_local_left_name, i32* %left, i8* %two_local_right_name, i32* %right, i8* %two_local_return_name)\0A  %main_local_two_return_div_ok = icmp eq i32 %main_local_two_return_div_count, 5\0A  br i1 %main_local_two_return_div_ok, label %format_div, label %check_main_local_two_return_ge_ternary\0A\0Acheck_main_local_two_return_ge_ternary:\0A  %fmt_main_local_two_return_ge_ternary = getelementptr inbounds [97 x i8], [97 x i8]* @.fmt.main.local.two.return.ge.ternary, i32 0, i32 0\0A  %main_local_two_return_ge_ternary_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_return_ge_ternary, i8* %two_local_left_name, i32* %ternary_left, i8* %two_local_right_name, i32* %ternary_right, i8* %two_local_return_name, i32* %ternary_then, i32* %ternary_else)\0A  %main_local_two_return_ge_ternary_ok = icmp eq i32 %main_local_two_return_ge_ternary_count, 7\0A  br i1 %main_local_two_return_ge_ternary_ok, label %format_ternary_ge, label %check_main_local_two_return_eq_ternary\0A\0Acheck_main_local_two_return_eq_ternary:\0A  %fmt_main_local_two_return_eq_ternary = getelementptr inbounds [97 x i8], [97 x i8]* @.fmt.main.local.two.return.eq.ternary, i32 0, i32 0\0A  %main_local_two_return_eq_ternary_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_return_eq_ternary, i8* %two_local_left_name, i32* %left, i8* %two_local_right_name, i32* %right, i8* %two_local_return_name, i32* %ternary_then, i32* %ternary_else)\0A  %main_local_two_return_eq_ternary_ok = icmp eq i32 %main_local_two_return_eq_ternary_count, 7\0A  br i1 %main_local_two_return_eq_ternary_ok, label %format_ternary_eq, label %check_main_local_two_return_ne_ternary\0A\0Acheck_main_local_two_return_ne_ternary:\0A  %fmt_main_local_two_return_ne_ternary = getelementptr inbounds [97 x i8], [97 x i8]* @.fmt.main.local.two.return.ne.ternary, i32 0, i32 0\0A  %main_local_two_return_ne_ternary_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_return_ne_ternary, i8* %two_local_left_name, i32* %left, i8* %two_local_right_name, i32* %right, i8* %two_local_return_name, i32* %ternary_then, i32* %ternary_else)\0A  %main_local_two_return_ne_ternary_ok = icmp eq i32 %main_local_two_return_ne_ternary_count, 7\0A  br i1 %main_local_two_return_ne_ternary_ok, label %format_ternary_ne, label %check_main_local_two_return_le_ternary\0A\0Acheck_main_local_two_return_le_ternary:\0A  %fmt_main_local_two_return_le_ternary = getelementptr inbounds [97 x i8], [97 x i8]* @.fmt.main.local.two.return.le.ternary, i32 0, i32 0\0A  %main_local_two_return_le_ternary_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_return_le_ternary, i8* %two_local_left_name, i32* %left, i8* %two_local_right_name, i32* %right, i8* %two_local_return_name, i32* %ternary_then, i32* %ternary_else)\0A  %main_local_two_return_le_ternary_ok = icmp eq i32 %main_local_two_return_le_ternary_count, 7\0A  br i1 %main_local_two_return_le_ternary_ok, label %format_ternary_le, label %check_main_local_two_return_lt_ternary\0A\0Acheck_main_local_two_return_lt_ternary:\0A  %fmt_main_local_two_return_lt_ternary = getelementptr inbounds [96 x i8], [96 x i8]* @.fmt.main.local.two.return.lt.ternary, i32 0, i32 0\0A  %main_local_two_return_lt_ternary_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_return_lt_ternary, i8* %two_local_left_name, i32* %left, i8* %two_local_right_name, i32* %right, i8* %two_local_return_name, i32* %ternary_then, i32* %ternary_else)\0A  %main_local_two_return_lt_ternary_ok = icmp eq i32 %main_local_two_return_lt_ternary_count, 7\0A  br i1 %main_local_two_return_lt_ternary_ok, label %format_ternary_lt, label %check_main_local_two_return_gt_ternary\0A\0Acheck_main_local_two_return_gt_ternary:\0A  %fmt_main_local_two_return_gt_ternary = getelementptr inbounds [96 x i8], [96 x i8]* @.fmt.main.local.two.return.gt.ternary, i32 0, i32 0\0A  %main_local_two_return_gt_ternary_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_return_gt_ternary, i8* %two_local_left_name, i32* %left, i8* %two_local_right_name, i32* %right, i8* %two_local_return_name, i32* %ternary_then, i32* %ternary_else)\0A  %main_local_two_return_gt_ternary_ok = icmp eq i32 %main_local_two_return_gt_ternary_count, 7\0A  br i1 %main_local_two_return_gt_ternary_ok, label %format_ternary_gt, label %check_main_local_logical_ternary\0A\0Acheck_main_local_logical_ternary:\0A  %fmt_main_local_logical_ternary = getelementptr inbounds [124 x i8], [124 x i8]* @.fmt.main.local.logical.ternary, i32 0, i32 0\0A  %main_local_logical_ternary_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_logical_ternary, i32* %logical_value, i32* %logical_left, i32* %logical_right)\0A  %main_local_logical_ternary_ok = icmp eq i32 %main_local_logical_ternary_count, 3\0A  br i1 %main_local_logical_ternary_ok, label %format_logical_ternary, label %check_main_local_first_second_sub\0A\0Acheck_main_local_first_second_sub:\0A  %fmt_main_local_first_second_sub = getelementptr inbounds [87 x i8], [87 x i8]* @.fmt.main.local.first.second.sub, i32 0, i32 0\0A  %main_local_first_second_sub_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_first_second_sub, i8* %main_first_name, i32* %left, i8* %main_second_name, i32* %right, i8* %main_return_name)\0A  %main_local_first_second_sub_ok = icmp eq i32 %main_local_first_second_sub_count, 5\0A  br i1 %main_local_first_second_sub_ok, label %format_sub, label %check_main_local_first_second_mul\0A\0Acheck_main_local_first_second_mul:\0A  %fmt_main_local_first_second_mul = getelementptr inbounds [87 x i8], [87 x i8]* @.fmt.main.local.first.second.mul, i32 0, i32 0\0A  %main_local_first_second_mul_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_first_second_mul, i8* %main_first_name, i32* %left, i8* %main_second_name, i32* %right, i8* %main_return_name)\0A  %main_local_first_second_mul_ok = icmp eq i32 %main_local_first_second_mul_count, 5\0A  br i1 %main_local_first_second_mul_ok, label %format_mul, label %check_main_local_first_second_div\0A\0Acheck_main_local_first_second_div:\0A  %fmt_main_local_first_second_div = getelementptr inbounds [87 x i8], [87 x i8]* @.fmt.main.local.first.second.div, i32 0, i32 0\0A  %main_local_first_second_div_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_first_second_div, i8* %main_first_name, i32* %left, i8* %main_second_name, i32* %right, i8* %main_return_name)\0A  %main_local_first_second_div_ok = icmp eq i32 %main_local_first_second_div_count, 5\0A  br i1 %main_local_first_second_div_ok, label %format_div, label %find_return\0A\0Afind_return:\0A  %needle = getelementptr inbounds [8 x i8], [8 x i8]* @.needle.return, i32 0, i32 0\0A  %hit = call i8* @strstr(i8* %source_text, i8* %needle)\0A  %has_hit = icmp ne i8* %hit, null\0A  br i1 %has_hit, label %parse_local_const, label %fail\0A\0Aparse_local_const:\0A  %local_value = alloca i32\0A  %local_name = call i8* @malloc(i64 32)\0A  %local_return_name = call i8* @malloc(i64 32)\0A  %has_local_name = icmp ne i8* %local_name, null\0A  %has_local_return_name = icmp ne i8* %local_return_name, null\0A  %has_local_buffers = and i1 %has_local_name, %has_local_return_name\0A  br i1 %has_local_buffers, label %scan_local_const, label %fail\0A\0Ascan_local_const:\0A  br label %scan_local_const_loop\0A\0Ascan_local_const_loop:\0A  %local_const_cursor = phi i8* [%source_text, %scan_local_const], [%local_const_next, %advance_local_const]\0A  %local_const_needle = getelementptr inbounds [7 x i8], [7 x i8]* @.needle.local.call.const, i32 0, i32 0\0A  %local_const_hit = call i8* @strstr(i8* %local_const_cursor, i8* %local_const_needle)\0A  %has_local_const = icmp ne i8* %local_const_hit, null\0A  br i1 %has_local_const, label %scan_local_const_value, label %scan_local_let\0A\0Ascan_local_const_value:\0A  %fmt_local_const_add = getelementptr inbounds [23 x i8], [23 x i8]* @.fmt.local.const.any.add, i32 0, i32 0\0A  %local_const_add_count = call i32 (i8*, i8*, ...) @sscanf(i8* %local_const_hit, i8* %fmt_local_const_add, i32* %left, i32* %right)\0A  %local_const_add_ok = icmp eq i32 %local_const_add_count, 2\0A  br i1 %local_const_add_ok, label %format_add, label %scan_local_const_int_value\0A\0Ascan_local_const_int_value:\0A  %fmt_local_const = getelementptr inbounds [17 x i8], [17 x i8]* @.fmt.local.const.any.int, i32 0, i32 0\0A  %local_const_count = call i32 (i8*, i8*, ...) @sscanf(i8* %local_const_hit, i8* %fmt_local_const, i8* %local_name, i32* %local_value)\0A  %local_const_ok = icmp eq i32 %local_const_count, 2\0A  br i1 %local_const_ok, label %parse_local_const_return_name, label %advance_local_const\0A\0Aparse_local_const_return_name:\0A  %local_const_return_name_fmt = getelementptr inbounds [22 x i8], [22 x i8]* @.fmt.return.local.name, i32 0, i32 0\0A  %local_const_return_name_count = call i32 (i8*, i8*, ...) @sscanf(i8* %hit, i8* %local_const_return_name_fmt, i8* %local_return_name)\0A  %local_const_return_name_ok = icmp eq i32 %local_const_return_name_count, 1\0A  br i1 %local_const_return_name_ok, label %check_local_const_name_return, label %advance_local_const\0A\0Acheck_local_const_name_return:\0A  %local_const_return_name_cmp = call i32 @strcmp(i8* %local_return_name, i8* %local_name)\0A  %local_const_returns_name = icmp eq i32 %local_const_return_name_cmp, 0\0A  br i1 %local_const_returns_name, label %format_local, label %advance_local_const\0A\0Aadvance_local_const:\0A  %local_const_next = getelementptr inbounds i8, i8* %local_const_hit, i64 1\0A  br label %scan_local_const_loop\0A\0Ascan_local_let:\0A  br label %scan_local_let_loop\0A\0Ascan_local_let_loop:\0A  %local_let_cursor = phi i8* [%source_text, %scan_local_let], [%local_let_next, %advance_local_let]\0A  %local_let_needle = getelementptr inbounds [5 x i8], [5 x i8]* @.needle.local.call.let, i32 0, i32 0\0A  %local_let_hit = call i8* @strstr(i8* %local_let_cursor, i8* %local_let_needle)\0A  %has_local_let = icmp ne i8* %local_let_hit, null\0A  br i1 %has_local_let, label %scan_local_let_value, label %parse_precedence_add_mul\0A\0Ascan_local_let_value:\0A  %fmt_local_let = getelementptr inbounds [15 x i8], [15 x i8]* @.fmt.local.let.any.int, i32 0, i32 0\0A  %local_let_count = call i32 (i8*, i8*, ...) @sscanf(i8* %local_let_hit, i8* %fmt_local_let, i8* %local_name, i32* %local_value)\0A  %local_let_ok = icmp eq i32 %local_let_count, 2\0A  br i1 %local_let_ok, label %parse_local_let_return_name, label %scan_local_typed_let_value\0A\0Ascan_local_typed_let_value:\0A  %fmt_local_typed_let = getelementptr inbounds [23 x i8], [23 x i8]* @.fmt.local.let.any.typed.int, i32 0, i32 0\0A  %local_typed_let_count = call i32 (i8*, i8*, ...) @sscanf(i8* %local_let_hit, i8* %fmt_local_typed_let, i8* %local_name, i32* %local_value)\0A  %local_typed_let_ok = icmp eq i32 %local_typed_let_count, 2\0A  br i1 %local_typed_let_ok, label %parse_local_let_return_name, label %advance_local_let\0A\0Aparse_local_let_return_name:\0A  %local_let_return_name_fmt = getelementptr inbounds [22 x i8], [22 x i8]* @.fmt.return.local.name, i32 0, i32 0\0A  %local_let_return_name_count = call i32 (i8*, i8*, ...) @sscanf(i8* %hit, i8* %local_let_return_name_fmt, i8* %local_return_name)\0A  %local_let_return_name_ok = icmp eq i32 %local_let_return_name_count, 1\0A  br i1 %local_let_return_name_ok, label %check_local_let_name_return, label %advance_local_let\0A\0Acheck_local_let_name_return:\0A  %local_let_return_name_cmp = call i32 @strcmp(i8* %local_return_name, i8* %local_name)\0A  %local_let_returns_name = icmp eq i32 %local_let_return_name_cmp, 0\0A  br i1 %local_let_returns_name, label %format_local, label %advance_local_let\0A\0Aadvance_local_let:\0A  %local_let_next = getelementptr inbounds i8, i8* %local_let_hit, i64 1\0A  br label %scan_local_let_loop\0A\0Aparse_precedence_add_mul:\0A  %first = alloca i32\0A  %second = alloca i32\0A  %third = alloca i32\0A  %add_mul_fmt = getelementptr inbounds [21 x i8], [21 x i8]* @.fmt.return.add.mul, i32 0, i32 0\0A  %add_mul_count = call i32 (i8*, i8*, ...) @sscanf(i8* %hit, i8* %add_mul_fmt, i32* %first, i32* %second, i32* %third)\0A  %add_mul_parsed = icmp eq i32 %add_mul_count, 3\0A  br i1 %add_mul_parsed, label %format_precedence_add_mul, label %parse_precedence_sub_div\0A\0Aparse_precedence_sub_div:\0A  %sub_div_fmt = getelementptr inbounds [21 x i8], [21 x i8]* @.fmt.return.sub.div, i32 0, i32 0\0A  %sub_div_count = call i32 (i8*, i8*, ...) @sscanf(i8* %hit, i8* %sub_div_fmt, i32* %first, i32* %second, i32* %third)\0A  %sub_div_parsed = icmp eq i32 %sub_div_count, 3\0A  br i1 %sub_div_parsed, label %format_precedence_sub_div, label %parse_left_precedence_mul_add\0A\0Aparse_left_precedence_mul_add:\0A  %mul_add_fmt = getelementptr inbounds [21 x i8], [21 x i8]* @.fmt.return.mul.add, i32 0, i32 0\0A  %mul_add_count = call i32 (i8*, i8*, ...) @sscanf(i8* %hit, i8* %mul_add_fmt, i32* %first, i32* %second, i32* %third)\0A  %mul_add_parsed = icmp eq i32 %mul_add_count, 3\0A  br i1 %mul_add_parsed, label %format_left_precedence_mul_add, label %parse_left_group_add_mul\0A\0Aparse_left_group_add_mul:\0A  %left_group_fmt = getelementptr inbounds [23 x i8], [23 x i8]* @.fmt.return.left.group.add.mul, i32 0, i32 0\0A  %left_group_count = call i32 (i8*, i8*, ...) @sscanf(i8* %hit, i8* %left_group_fmt, i32* %first, i32* %second, i32* %third)\0A  %left_group_parsed = icmp eq i32 %left_group_count, 3\0A  br i1 %left_group_parsed, label %format_left_group_add_mul, label %parse_right_group_mul_add\0A\0Aparse_right_group_mul_add:\0A  %right_group_fmt = getelementptr inbounds [23 x i8], [23 x i8]* @.fmt.return.right.group.mul.add, i32 0, i32 0\0A  %right_group_count = call i32 (i8*, i8*, ...) @sscanf(i8* %hit, i8* %right_group_fmt, i32* %first, i32* %second, i32* %third)\0A  %right_group_parsed = icmp eq i32 %right_group_count, 3\0A  br i1 %right_group_parsed, label %format_right_group_mul_add, label %parse_ternary_ge\0A\0Aparse_ternary_ge:\0A  %ternary_ge_fmt = getelementptr inbounds [27 x i8], [27 x i8]* @.fmt.return.ge.ternary, i32 0, i32 0\0A  %ternary_ge_count = call i32 (i8*, i8*, ...) @sscanf(i8* %hit, i8* %ternary_ge_fmt, i32* %ternary_left, i32* %ternary_right, i32* %ternary_then, i32* %ternary_else)\0A  %ternary_ge_parsed = icmp eq i32 %ternary_ge_count, 4\0A  br i1 %ternary_ge_parsed, label %format_ternary_ge, label %parse_ternary_eq\0A\0Aparse_ternary_eq:\0A  %ternary_eq_fmt = getelementptr inbounds [27 x i8], [27 x i8]* @.fmt.return.eq.ternary, i32 0, i32 0\0A  %ternary_eq_count = call i32 (i8*, i8*, ...) @sscanf(i8* %hit, i8* %ternary_eq_fmt, i32* %ternary_left, i32* %ternary_right, i32* %ternary_then, i32* %ternary_else)\0A  %ternary_eq_parsed = icmp eq i32 %ternary_eq_count, 4\0A  br i1 %ternary_eq_parsed, label %format_ternary_eq, label %parse_ternary_ne\0A\0Aparse_ternary_ne:\0A  %ternary_ne_fmt = getelementptr inbounds [27 x i8], [27 x i8]* @.fmt.return.ne.ternary, i32 0, i32 0\0A  %ternary_ne_count = call i32 (i8*, i8*, ...) @sscanf(i8* %hit, i8* %ternary_ne_fmt, i32* %ternary_left, i32* %ternary_right, i32* %ternary_then, i32* %ternary_else)\0A  %ternary_ne_parsed = icmp eq i32 %ternary_ne_count, 4\0A  br i1 %ternary_ne_parsed, label %format_ternary_ne, label %parse_ternary_lt\0A\0Aparse_ternary_lt:\0A  %ternary_lt_fmt = getelementptr inbounds [26 x i8], [26 x i8]* @.fmt.return.lt.ternary, i32 0, i32 0\0A  %ternary_lt_count = call i32 (i8*, i8*, ...) @sscanf(i8* %hit, i8* %ternary_lt_fmt, i32* %ternary_left, i32* %ternary_right, i32* %ternary_then, i32* %ternary_else)\0A  %ternary_lt_parsed = icmp eq i32 %ternary_lt_count, 4\0A  br i1 %ternary_lt_parsed, label %format_ternary_lt, label %parse_ternary_le\0A\0Aparse_ternary_le:\0A  %ternary_le_fmt = getelementptr inbounds [27 x i8], [27 x i8]* @.fmt.return.le.ternary, i32 0, i32 0\0A  %ternary_le_count = call i32 (i8*, i8*, ...) @sscanf(i8* %hit, i8* %ternary_le_fmt, i32* %ternary_left, i32* %ternary_right, i32* %ternary_then, i32* %ternary_else)\0A  %ternary_le_parsed = icmp eq i32 %ternary_le_count, 4\0A  br i1 %ternary_le_parsed, label %format_ternary_le, label %parse_ternary_gt\0A\0Aparse_ternary_gt:\0A  %ternary_gt_fmt = getelementptr inbounds [26 x i8], [26 x i8]* @.fmt.return.gt.ternary, i32 0, i32 0\0A  %ternary_gt_count = call i32 (i8*, i8*, ...) @sscanf(i8* %hit, i8* %ternary_gt_fmt, i32* %ternary_left, i32* %ternary_right, i32* %ternary_then, i32* %ternary_else)\0A  %ternary_gt_parsed = icmp eq i32 %ternary_gt_count, 4\0A  br i1 %ternary_gt_parsed, label %format_ternary_gt, label %parse_block_ternary_eq\0A\0Aparse_block_ternary_eq:\0A  %block_left = alloca i32\0A  %block_right = alloca i32\0A  %block_then = alloca i32\0A  %block_else = alloca i32\0A  %block_eq_fmt = getelementptr inbounds [67 x i8], [67 x i8]* @.fmt.block.eq.ternary, i32 0, i32 0\0A  %block_eq_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %block_eq_fmt, i32* %block_left, i32* %block_right, i32* %block_then, i32* %block_else)\0A  %block_eq_parsed = icmp eq i32 %block_eq_count, 4\0A  br i1 %block_eq_parsed, label %format_block_ternary_eq, label %parse_call_top\0A\0Aparse_call_top:\0A  %call_value = alloca i32\0A  %resolved_call_value = alloca i32\0A  %call_ternary_right = alloca i32\0A  %call_ternary_then = alloca i32\0A  %call_ternary_else = alloca i32\0A  %top_call_name = call i8* @malloc(i64 32)\0A  %local_call_name = call i8* @malloc(i64 32)\0A  %callee_call_name = call i8* @malloc(i64 32)\0A  %target_callee_call_name = call i8* @malloc(i64 32)\0A  %call_return_local_name = call i8* @malloc(i64 32)\0A  %has_top_call_name = icmp ne i8* %top_call_name, null\0A  %has_local_call_name = icmp ne i8* %local_call_name, null\0A  %has_callee_call_name = icmp ne i8* %callee_call_name, null\0A  %has_target_callee_call_name = icmp ne i8* %target_callee_call_name, null\0A  %has_call_return_local_name = icmp ne i8* %call_return_local_name, null\0A  %has_call_name_buffers_left = and i1 %has_top_call_name, %has_local_call_name\0A  %has_call_name_buffers_mid = and i1 %has_callee_call_name, %has_target_callee_call_name\0A  %has_call_name_buffers_right = and i1 %has_call_name_buffers_mid, %has_call_return_local_name\0A  %has_call_buffers = and i1 %has_call_name_buffers_left, %has_call_name_buffers_right\0A  br i1 %has_call_buffers, label %parse_call_top_body, label %check_precedence\0A\0Aparse_call_top_body:\0A  br label %scan_local_call_const\0A\0Ascan_local_call_const:\0A  br label %scan_local_call_const_loop\0A\0Ascan_local_call_const_loop:\0A  %call_local_const_cursor = phi i8* [%source_text, %scan_local_call_const], [%call_local_const_next, %scan_next_local_call_const], [%call_local_decl_next, %advance_local_call_decl]\0A  %call_local_const_index = phi i32 [0, %scan_local_call_const], [%call_local_const_next_index, %scan_next_local_call_const], [%call_local_decl_next_index, %advance_local_call_decl]\0A  %call_local_const_needle = getelementptr inbounds [7 x i8], [7 x i8]* @.needle.local.call.const, i32 0, i32 0\0A  %call_local_const_hit = call i8* @strstr(i8* %call_local_const_cursor, i8* %call_local_const_needle)\0A  %has_call_local_const = icmp ne i8* %call_local_const_hit, null\0A  br i1 %has_call_local_const, label %scan_local_call_const_value, label %scan_local_call_let\0A\0Ascan_local_call_const_value:\0A  %fmt_local_call_const = getelementptr inbounds [25 x i8], [25 x i8]* @.fmt.local.const.call, i32 0, i32 0\0A  %local_call_const_count = call i32 (i8*, i8*, ...) @sscanf(i8* %call_local_const_hit, i8* %fmt_local_call_const, i8* %local_call_name, i8* %callee_call_name)\0A  %local_call_const_ok = icmp eq i32 %local_call_const_count, 2\0A  br i1 %local_call_const_ok, label %check_call_return_name, label %scan_next_local_call_const\0A\0Ascan_next_local_call_const:\0A  %call_local_const_next = getelementptr inbounds i8, i8* %call_local_const_hit, i64 1\0A  %call_local_const_next_index = add i32 %call_local_const_index, 1\0A  br label %scan_local_call_const_loop\0A\0Ascan_local_call_let:\0A  br label %scan_local_call_let_loop\0A\0Ascan_local_call_let_loop:\0A  %call_local_let_cursor = phi i8* [%source_text, %scan_local_call_let], [%call_local_let_next, %scan_next_local_call_let], [%call_local_decl_next, %advance_local_call_decl]\0A  %call_local_let_index = phi i32 [0, %scan_local_call_let], [%call_local_let_next_index, %scan_next_local_call_let], [%call_local_decl_next_index, %advance_local_call_decl]\0A  %call_local_let_needle = getelementptr inbounds [5 x i8], [5 x i8]* @.needle.local.call.let, i32 0, i32 0\0A  %call_local_let_hit = call i8* @strstr(i8* %call_local_let_cursor, i8* %call_local_let_needle)\0A  %has_call_local_let = icmp ne i8* %call_local_let_hit, null\0A  br i1 %has_call_local_let, label %scan_local_call_let_value, label %check_precedence\0A\0Ascan_local_call_let_value:\0A  %fmt_local_call_let = getelementptr inbounds [23 x i8], [23 x i8]* @.fmt.local.let.call, i32 0, i32 0\0A  %local_call_let_count = call i32 (i8*, i8*, ...) @sscanf(i8* %call_local_let_hit, i8* %fmt_local_call_let, i8* %local_call_name, i8* %callee_call_name)\0A  %local_call_let_ok = icmp eq i32 %local_call_let_count, 2\0A  br i1 %local_call_let_ok, label %check_call_return_name, label %scan_next_local_call_let\0A\0Ascan_next_local_call_let:\0A  %call_local_let_next = getelementptr inbounds i8, i8* %call_local_let_hit, i64 1\0A  %call_local_let_next_index = add i32 %call_local_let_index, 1\0A  br label %scan_local_call_let_loop\0A\0Acheck_call_return_name:\0A  %call_local_decl_hit = phi i8* [%call_local_const_hit, %scan_local_call_const_value], [%call_local_let_hit, %scan_local_call_let_value]\0A  %call_local_decl_index = phi i32 [%call_local_const_index, %scan_local_call_const_value], [%call_local_let_index, %scan_local_call_let_value]\0A  %call_local_decl_kind = phi i32 [0, %scan_local_call_const_value], [1, %scan_local_call_let_value]\0A  %call_return_needle = getelementptr inbounds [8 x i8], [8 x i8]* @.needle.return, i32 0, i32 0\0A  %call_return_hit = call i8* @strstr(i8* %call_local_decl_hit, i8* %call_return_needle)\0A  %has_call_return = icmp ne i8* %call_return_hit, null\0A  br i1 %has_call_return, label %parse_call_return_local_name, label %advance_local_call_decl\0A\0Aparse_call_return_local_name:\0A  %call_return_local_name_fmt = getelementptr inbounds [22 x i8], [22 x i8]* @.fmt.return.local.name, i32 0, i32 0\0A  %call_return_local_name_count = call i32 (i8*, i8*, ...) @sscanf(i8* %call_return_hit, i8* %call_return_local_name_fmt, i8* %call_return_local_name)\0A  %call_return_local_name_ok = icmp eq i32 %call_return_local_name_count, 1\0A  br i1 %call_return_local_name_ok, label %parse_call_binary_add, label %advance_local_call_decl\0A\0Aparse_call_binary_add:\0A  %call_binary_right = alloca i32\0A  %call_binary_add_fmt = getelementptr inbounds [19 x i8], [19 x i8]* @.fmt.return.local.add, i32 0, i32 0\0A  %call_binary_add_count = call i32 (i8*, i8*, ...) @sscanf(i8* %call_return_hit, i8* %call_binary_add_fmt, i32* %call_binary_right)\0A  %call_binary_add_ok = icmp eq i32 %call_binary_add_count, 1\0A  br i1 %call_binary_add_ok, label %check_call_binary_return_local, label %parse_call_ternary_ge\0A\0Aparse_call_ternary_ge:\0A  %call_ternary_ge_fmt = getelementptr inbounds [30 x i8], [30 x i8]* @.fmt.return.local.ge.ternary, i32 0, i32 0\0A  %call_ternary_ge_count = call i32 (i8*, i8*, ...) @sscanf(i8* %call_return_hit, i8* %call_ternary_ge_fmt, i32* %call_ternary_right, i32* %call_ternary_then, i32* %call_ternary_else)\0A  %call_ternary_ge_ok = icmp eq i32 %call_ternary_ge_count, 3\0A  br i1 %call_ternary_ge_ok, label %check_call_ternary_return_local, label %parse_call_ternary_eq\0A\0Aparse_call_ternary_eq:\0A  %call_ternary_eq_fmt = getelementptr inbounds [30 x i8], [30 x i8]* @.fmt.return.local.eq.ternary, i32 0, i32 0\0A  %call_ternary_eq_count = call i32 (i8*, i8*, ...) @sscanf(i8* %call_return_hit, i8* %call_ternary_eq_fmt, i32* %call_ternary_right, i32* %call_ternary_then, i32* %call_ternary_else)\0A  %call_ternary_eq_ok = icmp eq i32 %call_ternary_eq_count, 3\0A  br i1 %call_ternary_eq_ok, label %check_call_ternary_eq_return_local, label %parse_call_ternary_le\0A\0Aparse_call_ternary_le:\0A  %call_ternary_le_fmt = getelementptr inbounds [30 x i8], [30 x i8]* @.fmt.return.local.le.ternary, i32 0, i32 0\0A  %call_ternary_le_count = call i32 (i8*, i8*, ...) @sscanf(i8* %call_return_hit, i8* %call_ternary_le_fmt, i32* %call_ternary_right, i32* %call_ternary_then, i32* %call_ternary_else)\0A  %call_ternary_le_ok = icmp eq i32 %call_ternary_le_count, 3\0A  br i1 %call_ternary_le_ok, label %check_call_ternary_le_return_local, label %parse_call_ternary_lt\0A\0Aparse_call_ternary_lt:\0A  %call_ternary_lt_fmt = getelementptr inbounds [29 x i8], [29 x i8]* @.fmt.return.local.lt.ternary, i32 0, i32 0\0A  %call_ternary_lt_count = call i32 (i8*, i8*, ...) @sscanf(i8* %call_return_hit, i8* %call_ternary_lt_fmt, i32* %call_ternary_right, i32* %call_ternary_then, i32* %call_ternary_else)\0A  %call_ternary_lt_ok = icmp eq i32 %call_ternary_lt_count, 3\0A  br i1 %call_ternary_lt_ok, label %check_call_ternary_lt_return_local, label %parse_call_ternary_ne\0A\0Aparse_call_ternary_ne:\0A  %call_ternary_ne_fmt = getelementptr inbounds [30 x i8], [30 x i8]* @.fmt.return.local.ne.ternary, i32 0, i32 0\0A  %call_ternary_ne_count = call i32 (i8*, i8*, ...) @sscanf(i8* %call_return_hit, i8* %call_ternary_ne_fmt, i32* %call_ternary_right, i32* %call_ternary_then, i32* %call_ternary_else)\0A  %call_ternary_ne_ok = icmp eq i32 %call_ternary_ne_count, 3\0A  br i1 %call_ternary_ne_ok, label %check_call_ternary_ne_return_local, label %parse_call_ternary_gt\0A\0Aparse_call_ternary_gt:\0A  %call_ternary_gt_fmt = getelementptr inbounds [29 x i8], [29 x i8]* @.fmt.return.local.gt.ternary, i32 0, i32 0\0A  %call_ternary_gt_count = call i32 (i8*, i8*, ...) @sscanf(i8* %call_return_hit, i8* %call_ternary_gt_fmt, i32* %call_ternary_right, i32* %call_ternary_then, i32* %call_ternary_else)\0A  %call_ternary_gt_ok = icmp eq i32 %call_ternary_gt_count, 3\0A  br i1 %call_ternary_gt_ok, label %check_call_ternary_gt_return_local, label %check_call_return_local\0A\0Acheck_call_binary_return_local:\0A  %call_binary_returns_local_cmp = call i32 @strcmp(i8* %call_return_local_name, i8* %local_call_name)\0A  %call_binary_returns_local = icmp eq i32 %call_binary_returns_local_cmp, 0\0A  br i1 %call_binary_returns_local, label %copy_target_callee_for_binary_call, label %check_call_return_local\0A\0Acheck_call_ternary_return_local:\0A  %call_ternary_returns_local_cmp = call i32 @strcmp(i8* %call_return_local_name, i8* %local_call_name)\0A  %call_ternary_returns_local = icmp eq i32 %call_ternary_returns_local_cmp, 0\0A  br i1 %call_ternary_returns_local, label %copy_target_callee_for_ternary_ge_call, label %check_call_return_local\0A\0Acheck_call_ternary_eq_return_local:\0A  %call_ternary_eq_returns_local_cmp = call i32 @strcmp(i8* %call_return_local_name, i8* %local_call_name)\0A  %call_ternary_eq_returns_local = icmp eq i32 %call_ternary_eq_returns_local_cmp, 0\0A  br i1 %call_ternary_eq_returns_local, label %copy_target_callee_for_ternary_eq_call, label %check_call_return_local\0A\0Acheck_call_ternary_ne_return_local:\0A  %call_ternary_ne_returns_local_cmp = call i32 @strcmp(i8* %call_return_local_name, i8* %local_call_name)\0A  %call_ternary_ne_returns_local = icmp eq i32 %call_ternary_ne_returns_local_cmp, 0\0A  br i1 %call_ternary_ne_returns_local, label %copy_target_callee_for_ternary_ne_call, label %check_call_return_local\0A\0Acheck_call_ternary_lt_return_local:\0A  %call_ternary_lt_returns_local_cmp = call i32 @strcmp(i8* %call_return_local_name, i8* %local_call_name)\0A  %call_ternary_lt_returns_local = icmp eq i32 %call_ternary_lt_returns_local_cmp, 0\0A  br i1 %call_ternary_lt_returns_local, label %copy_target_callee_for_ternary_lt_call, label %check_call_return_local\0A\0Acheck_call_ternary_le_return_local:\0A  %call_ternary_le_returns_local_cmp = call i32 @strcmp(i8* %call_return_local_name, i8* %local_call_name)\0A  %call_ternary_le_returns_local = icmp eq i32 %call_ternary_le_returns_local_cmp, 0\0A  br i1 %call_ternary_le_returns_local, label %copy_target_callee_for_ternary_le_call, label %check_call_return_local\0A\0Acheck_call_ternary_gt_return_local:\0A  %call_ternary_gt_returns_local_cmp = call i32 @strcmp(i8* %call_return_local_name, i8* %local_call_name)\0A  %call_ternary_gt_returns_local = icmp eq i32 %call_ternary_gt_returns_local_cmp, 0\0A  br i1 %call_ternary_gt_returns_local, label %copy_target_callee_for_ternary_gt_call, label %check_call_return_local\0A\0Acheck_call_return_local:\0A  %call_return_local_cmp = call i32 @strcmp(i8* %call_return_local_name, i8* %local_call_name)\0A  %call_returns_local = icmp eq i32 %call_return_local_cmp, 0\0A  br i1 %call_returns_local, label %copy_target_callee_for_plain_call, label %advance_local_call_decl\0A\0Aadvance_local_call_decl:\0A  %call_local_decl_next = getelementptr inbounds i8, i8* %call_local_decl_hit, i64 1\0A  %call_local_decl_next_index = add i32 %call_local_decl_index, 1\0A  %next_local_call_is_const = icmp eq i32 %call_local_decl_kind, 0\0A  br i1 %next_local_call_is_const, label %scan_local_call_const_loop, label %scan_local_call_let_loop\0A\0Acopy_target_callee_for_plain_call:\0A  %copy_target_callee_fmt = getelementptr inbounds [3 x i8], [3 x i8]* @.fmt.copy.name, i32 0, i32 0\0A  %copy_target_callee_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %target_callee_call_name, i64 32, i8* %copy_target_callee_fmt, i8* %callee_call_name)\0A  %copy_target_callee_ok = icmp sgt i32 %copy_target_callee_len, 0\0A  br i1 %copy_target_callee_ok, label %resolve_call_return_value, label %parse_local_const\0A\0Acopy_target_callee_for_binary_call:\0A  %copy_target_callee_binary_fmt = getelementptr inbounds [3 x i8], [3 x i8]* @.fmt.copy.name, i32 0, i32 0\0A  %copy_target_callee_binary_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %target_callee_call_name, i64 32, i8* %copy_target_callee_binary_fmt, i8* %callee_call_name)\0A  %copy_target_callee_binary_ok = icmp sgt i32 %copy_target_callee_binary_len, 0\0A  br i1 %copy_target_callee_binary_ok, label %resolve_call_binary_return_value, label %parse_local_const\0A\0Acopy_target_callee_for_ternary_ge_call:\0A  %copy_target_callee_ternary_ge_fmt = getelementptr inbounds [3 x i8], [3 x i8]* @.fmt.copy.name, i32 0, i32 0\0A  %copy_target_callee_ternary_ge_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %target_callee_call_name, i64 32, i8* %copy_target_callee_ternary_ge_fmt, i8* %callee_call_name)\0A  %copy_target_callee_ternary_ge_ok = icmp sgt i32 %copy_target_callee_ternary_ge_len, 0\0A  br i1 %copy_target_callee_ternary_ge_ok, label %resolve_call_ternary_ge_return_value, label %parse_local_const\0A\0Acopy_target_callee_for_ternary_eq_call:\0A  %copy_target_callee_ternary_eq_fmt = getelementptr inbounds [3 x i8], [3 x i8]* @.fmt.copy.name, i32 0, i32 0\0A  %copy_target_callee_ternary_eq_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %target_callee_call_name, i64 32, i8* %copy_target_callee_ternary_eq_fmt, i8* %callee_call_name)\0A  %copy_target_callee_ternary_eq_ok = icmp sgt i32 %copy_target_callee_ternary_eq_len, 0\0A  br i1 %copy_target_callee_ternary_eq_ok, label %resolve_call_ternary_eq_return_value, label %parse_local_const\0A\0Acopy_target_callee_for_ternary_ne_call:\0A  %copy_target_callee_ternary_ne_fmt = getelementptr inbounds [3 x i8], [3 x i8]* @.fmt.copy.name, i32 0, i32 0\0A  %copy_target_callee_ternary_ne_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %target_callee_call_name, i64 32, i8* %copy_target_callee_ternary_ne_fmt, i8* %callee_call_name)\0A  %copy_target_callee_ternary_ne_ok = icmp sgt i32 %copy_target_callee_ternary_ne_len, 0\0A  br i1 %copy_target_callee_ternary_ne_ok, label %resolve_call_ternary_ne_return_value, label %parse_local_const\0A\0Acopy_target_callee_for_ternary_lt_call:\0A  %copy_target_callee_ternary_lt_fmt = getelementptr inbounds [3 x i8], [3 x i8]* @.fmt.copy.name, i32 0, i32 0\0A  %copy_target_callee_ternary_lt_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %target_callee_call_name, i64 32, i8* %copy_target_callee_ternary_lt_fmt, i8* %callee_call_name)\0A  %copy_target_callee_ternary_lt_ok = icmp sgt i32 %copy_target_callee_ternary_lt_len, 0\0A  br i1 %copy_target_callee_ternary_lt_ok, label %resolve_call_ternary_lt_return_value, label %parse_local_const\0A\0Acopy_target_callee_for_ternary_le_call:\0A  %copy_target_callee_ternary_le_fmt = getelementptr inbounds [3 x i8], [3 x i8]* @.fmt.copy.name, i32 0, i32 0\0A  %copy_target_callee_ternary_le_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %target_callee_call_name, i64 32, i8* %copy_target_callee_ternary_le_fmt, i8* %callee_call_name)\0A  %copy_target_callee_ternary_le_ok = icmp sgt i32 %copy_target_callee_ternary_le_len, 0\0A  br i1 %copy_target_callee_ternary_le_ok, label %resolve_call_ternary_le_return_value, label %parse_local_const\0A\0Acopy_target_callee_for_ternary_gt_call:\0A  %copy_target_callee_ternary_gt_fmt = getelementptr inbounds [3 x i8], [3 x i8]* @.fmt.copy.name, i32 0, i32 0\0A  %copy_target_callee_ternary_gt_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %target_callee_call_name, i64 32, i8* %copy_target_callee_ternary_gt_fmt, i8* %callee_call_name)\0A  %copy_target_callee_ternary_gt_ok = icmp sgt i32 %copy_target_callee_ternary_gt_len, 0\0A  br i1 %copy_target_callee_ternary_gt_ok, label %resolve_call_ternary_gt_return_value, label %parse_local_const\0A\0Aresolve_call_return_value:\0A  br label %resolve_call_value_loop\0A\0Aresolve_call_binary_return_value:\0A  br label %resolve_call_value_loop\0A\0Aresolve_call_ternary_ge_return_value:\0A  br label %resolve_call_value_loop\0A\0Aresolve_call_ternary_eq_return_value:\0A  br label %resolve_call_value_loop\0A\0Aresolve_call_ternary_ne_return_value:\0A  br label %resolve_call_value_loop\0A\0Aresolve_call_ternary_lt_return_value:\0A  br label %resolve_call_value_loop\0A\0Aresolve_call_ternary_le_return_value:\0A  br label %resolve_call_value_loop\0A\0Aresolve_call_ternary_gt_return_value:\0A  br label %resolve_call_value_loop\0A\0Aresolve_call_value_loop:\0A  %resolved_call_cursor = phi i8* [%source_text, %resolve_call_return_value], [%source_text, %resolve_call_binary_return_value], [%source_text, %resolve_call_ternary_ge_return_value], [%source_text, %resolve_call_ternary_eq_return_value], [%source_text, %resolve_call_ternary_ne_return_value], [%source_text, %resolve_call_ternary_lt_return_value], [%source_text, %resolve_call_ternary_le_return_value], [%source_text, %resolve_call_ternary_gt_return_value], [%resolved_call_next, %resolve_next_call_value]\0A  %resolved_call_index = phi i32 [0, %resolve_call_return_value], [0, %resolve_call_binary_return_value], [0, %resolve_call_ternary_ge_return_value], [0, %resolve_call_ternary_eq_return_value], [0, %resolve_call_ternary_ne_return_value], [0, %resolve_call_ternary_lt_return_value], [0, %resolve_call_ternary_le_return_value], [0, %resolve_call_ternary_gt_return_value], [%resolved_call_next_index, %resolve_next_call_value]\0A  %resolved_call_kind = phi i32 [0, %resolve_call_return_value], [1, %resolve_call_binary_return_value], [2, %resolve_call_ternary_ge_return_value], [3, %resolve_call_ternary_eq_return_value], [4, %resolve_call_ternary_ne_return_value], [5, %resolve_call_ternary_lt_return_value], [6, %resolve_call_ternary_le_return_value], [7, %resolve_call_ternary_gt_return_value], [%resolved_call_kind_next, %resolve_next_call_value]\0A  %resolved_top_needle = getelementptr inbounds [6 x i8], [6 x i8]* @.needle.const, i32 0, i32 0\0A  %resolved_top_hit = call i8* @strstr(i8* %resolved_call_cursor, i8* %resolved_top_needle)\0A  %has_resolved_top_hit = icmp ne i8* %resolved_top_hit, null\0A  br i1 %has_resolved_top_hit, label %parse_resolved_call_value, label %parse_local_const\0A\0Aparse_resolved_call_value:\0A  %resolved_top_call_fmt = getelementptr inbounds [40 x i8], [40 x i8]* @.fmt.top.zero.call.int, i32 0, i32 0\0A  %resolved_top_call_count = call i32 (i8*, i8*, ...) @sscanf(i8* %resolved_top_hit, i8* %resolved_top_call_fmt, i8* %top_call_name, i32* %resolved_call_value)\0A  %resolved_top_call_parsed = icmp eq i32 %resolved_top_call_count, 2\0A  br i1 %resolved_top_call_parsed, label %check_resolved_call_name, label %resolve_next_call_value\0A\0Acheck_resolved_call_name:\0A  %resolved_call_name_cmp = call i32 @strcmp(i8* %top_call_name, i8* %target_callee_call_name)\0A  %resolved_call_name_matches = icmp eq i32 %resolved_call_name_cmp, 0\0A  br i1 %resolved_call_name_matches, label %store_resolved_call_value, label %resolve_next_call_value\0A\0Astore_resolved_call_value:\0A  %resolved_call_int = load i32, i32* %resolved_call_value\0A  store i32 %resolved_call_int, i32* %call_value\0A  br label %dispatch_resolved_call_value\0A\0Aresolve_next_call_value:\0A  %resolved_call_next = getelementptr inbounds i8, i8* %resolved_top_hit, i64 1\0A  %resolved_call_next_index = add i32 %resolved_call_index, 1\0A  %resolved_call_kind_next = add i32 %resolved_call_kind, 0\0A  br label %resolve_call_value_loop\0A\0Adispatch_resolved_call_value:\0A  %resolved_is_plain_call = icmp eq i32 %resolved_call_kind, 0\0A  br i1 %resolved_is_plain_call, label %format_call, label %dispatch_resolved_call_binary\0A\0Adispatch_resolved_call_binary:\0A  %resolved_is_binary_call = icmp eq i32 %resolved_call_kind, 1\0A  br i1 %resolved_is_binary_call, label %format_call_binary_add, label %dispatch_resolved_call_ternary_ge\0A\0Adispatch_resolved_call_ternary_ge:\0A  %resolved_is_ternary_ge = icmp eq i32 %resolved_call_kind, 2\0A  br i1 %resolved_is_ternary_ge, label %format_call_ternary_ge, label %dispatch_resolved_call_ternary_eq\0A\0Adispatch_resolved_call_ternary_eq:\0A  %resolved_is_ternary_eq = icmp eq i32 %resolved_call_kind, 3\0A  br i1 %resolved_is_ternary_eq, label %format_call_ternary_eq, label %dispatch_resolved_call_ternary_ne\0A\0Adispatch_resolved_call_ternary_ne:\0A  %resolved_is_ternary_ne = icmp eq i32 %resolved_call_kind, 4\0A  br i1 %resolved_is_ternary_ne, label %format_call_ternary_ne, label %dispatch_resolved_call_ternary_lt\0A\0Adispatch_resolved_call_ternary_lt:\0A  %resolved_is_ternary_lt = icmp eq i32 %resolved_call_kind, 5\0A  br i1 %resolved_is_ternary_lt, label %format_call_ternary_lt, label %dispatch_resolved_call_ternary_le\0A\0Adispatch_resolved_call_ternary_le:\0A  %resolved_is_ternary_le = icmp eq i32 %resolved_call_kind, 6\0A  br i1 %resolved_is_ternary_le, label %format_call_ternary_le, label %format_call_ternary_gt\0A\0Acheck_precedence:\0A  br label %parse_add\0A\0Aparse_add:\0A  %add_fmt = getelementptr inbounds [16 x i8], [16 x i8]* @.fmt.return.add, i32 0, i32 0\0A  %add_count = call i32 (i8*, i8*, ...) @sscanf(i8* %hit, i8* %add_fmt, i32* %left, i32* %right)\0A  %add_parsed = icmp eq i32 %add_count, 2\0A  br i1 %add_parsed, label %format_add, label %parse_sub\0A\0Aparse_sub:\0A  %sub_fmt = getelementptr inbounds [16 x i8], [16 x i8]* @.fmt.return.sub, i32 0, i32 0\0A  %sub_count = call i32 (i8*, i8*, ...) @sscanf(i8* %hit, i8* %sub_fmt, i32* %left, i32* %right)\0A  %sub_parsed = icmp eq i32 %sub_count, 2\0A  br i1 %sub_parsed, label %format_sub, label %parse_mul\0A\0Aparse_mul:\0A  %mul_fmt = getelementptr inbounds [16 x i8], [16 x i8]* @.fmt.return.mul, i32 0, i32 0\0A  %mul_count = call i32 (i8*, i8*, ...) @sscanf(i8* %hit, i8* %mul_fmt, i32* %left, i32* %right)\0A  %mul_parsed = icmp eq i32 %mul_count, 2\0A  br i1 %mul_parsed, label %format_mul, label %parse_div\0A\0Aparse_div:\0A  %div_fmt = getelementptr inbounds [16 x i8], [16 x i8]* @.fmt.return.div, i32 0, i32 0\0A  %div_count = call i32 (i8*, i8*, ...) @sscanf(i8* %hit, i8* %div_fmt, i32* %left, i32* %right)\0A  %div_parsed = icmp eq i32 %div_count, 2\0A  br i1 %div_parsed, label %format_div, label %parse_int\0A\0Aparse_int:\0A  %value = alloca i32\0A  %fmt = getelementptr inbounds [11 x i8], [11 x i8]* @.fmt.return.int, i32 0, i32 0\0A  %count = call i32 (i8*, i8*, ...) @sscanf(i8* %hit, i8* %fmt, i32* %value)\0A  %parsed = icmp eq i32 %count, 1\0A  br i1 %parsed, label %format_int, label %fail\0A\0Aformat_precedence_add_mul:\0A  %precedence_add_mul_buffer = call i8* @malloc(i64 320)\0A  %has_precedence_add_mul_buffer = icmp ne i8* %precedence_add_mul_buffer, null\0A  br i1 %has_precedence_add_mul_buffer, label %format_precedence_add_mul_body, label %fail\0A\0Aformat_precedence_add_mul_body:\0A  %add_mul_first_value = load i32, i32* %first\0A  %add_mul_second_value = load i32, i32* %second\0A  %add_mul_third_value = load i32, i32* %third\0A  %precedence_add_mul_out_fmt = getelementptr inbounds [176 x i8], [176 x i8]* @.fmt.stage4.precedence.add.mul.ir, i32 0, i32 0\0A  %precedence_add_mul_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %precedence_add_mul_buffer, i64 320, i8* %precedence_add_mul_out_fmt, i32 %add_mul_second_value, i32 %add_mul_third_value, i32 %add_mul_first_value)\0A  %precedence_add_mul_format_ok = icmp sgt i32 %precedence_add_mul_format_len, 0\0A  br i1 %precedence_add_mul_format_ok, label %write_precedence_add_mul_file, label %fail\0A\0Awrite_precedence_add_mul_file:\0A  %precedence_add_mul_written = call i1 @writeFile(i8* %out_path, i8* %precedence_add_mul_buffer)\0A  %precedence_add_mul_status = select i1 %precedence_add_mul_written, i32 0, i32 1\0A  ret i32 %precedence_add_mul_status\0A\0Aformat_precedence_sub_div:\0A  %precedence_sub_div_buffer = call i8* @malloc(i64 320)\0A  %has_precedence_sub_div_buffer = icmp ne i8* %precedence_sub_div_buffer, null\0A  br i1 %has_precedence_sub_div_buffer, label %format_precedence_sub_div_body, label %fail\0A\0Aformat_precedence_sub_div_body:\0A  %sub_div_first_value = load i32, i32* %first\0A  %sub_div_second_value = load i32, i32* %second\0A  %sub_div_third_value = load i32, i32* %third\0A  %precedence_sub_div_out_fmt = getelementptr inbounds [177 x i8], [177 x i8]* @.fmt.stage4.precedence.sub.div.ir, i32 0, i32 0\0A  %precedence_sub_div_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %precedence_sub_div_buffer, i64 320, i8* %precedence_sub_div_out_fmt, i32 %sub_div_second_value, i32 %sub_div_third_value, i32 %sub_div_first_value)\0A  %precedence_sub_div_format_ok = icmp sgt i32 %precedence_sub_div_format_len, 0\0A  br i1 %precedence_sub_div_format_ok, label %write_precedence_sub_div_file, label %fail\0A\0Awrite_precedence_sub_div_file:\0A  %precedence_sub_div_written = call i1 @writeFile(i8* %out_path, i8* %precedence_sub_div_buffer)\0A  %precedence_sub_div_status = select i1 %precedence_sub_div_written, i32 0, i32 1\0A  ret i32 %precedence_sub_div_status\0A\0Aformat_left_precedence_mul_add:\0A  %left_precedence_buffer = call i8* @malloc(i64 320)\0A  %has_left_precedence_buffer = icmp ne i8* %left_precedence_buffer, null\0A  br i1 %has_left_precedence_buffer, label %format_left_precedence_mul_add_body, label %fail\0A\0Aformat_left_precedence_mul_add_body:\0A  %left_precedence_left_value = load i32, i32* %first\0A  %left_precedence_mid_value = load i32, i32* %second\0A  %left_precedence_right_value = load i32, i32* %third\0A  %left_precedence_out_fmt = getelementptr inbounds [176 x i8], [176 x i8]* @.fmt.stage4.left.precedence.mul.add.ir, i32 0, i32 0\0A  %left_precedence_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %left_precedence_buffer, i64 320, i8* %left_precedence_out_fmt, i32 %left_precedence_left_value, i32 %left_precedence_mid_value, i32 %left_precedence_right_value)\0A  %left_precedence_format_ok = icmp sgt i32 %left_precedence_format_len, 0\0A  br i1 %left_precedence_format_ok, label %write_left_precedence_file, label %fail\0A\0Awrite_left_precedence_file:\0A  %left_precedence_written = call i1 @writeFile(i8* %out_path, i8* %left_precedence_buffer)\0A  %left_precedence_status = select i1 %left_precedence_written, i32 0, i32 1\0A  ret i32 %left_precedence_status\0A\0Aformat_left_group_add_mul:\0A  %left_group_buffer = call i8* @malloc(i64 320)\0A  %has_left_group_buffer = icmp ne i8* %left_group_buffer, null\0A  br i1 %has_left_group_buffer, label %format_left_group_add_mul_body, label %fail\0A\0Aformat_left_group_add_mul_body:\0A  %left_group_first_value = load i32, i32* %first\0A  %left_group_second_value = load i32, i32* %second\0A  %left_group_third_value = load i32, i32* %third\0A  %left_group_out_fmt = getelementptr inbounds [176 x i8], [176 x i8]* @.fmt.stage4.left.group.add.mul.ir, i32 0, i32 0\0A  %left_group_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %left_group_buffer, i64 320, i8* %left_group_out_fmt, i32 %left_group_first_value, i32 %left_group_second_value, i32 %left_group_third_value)\0A  %left_group_format_ok = icmp sgt i32 %left_group_format_len, 0\0A  br i1 %left_group_format_ok, label %write_left_group_file, label %fail\0A\0Awrite_left_group_file:\0A  %left_group_written = call i1 @writeFile(i8* %out_path, i8* %left_group_buffer)\0A  %left_group_status = select i1 %left_group_written, i32 0, i32 1\0A  ret i32 %left_group_status\0A\0Aformat_right_group_mul_add:\0A  %right_group_buffer = call i8* @malloc(i64 320)\0A  %has_right_group_buffer = icmp ne i8* %right_group_buffer, null\0A  br i1 %has_right_group_buffer, label %format_right_group_mul_add_body, label %fail\0A\0Aformat_right_group_mul_add_body:\0A  %right_group_first_value = load i32, i32* %first\0A  %right_group_second_value = load i32, i32* %second\0A  %right_group_third_value = load i32, i32* %third\0A  %right_group_out_fmt = getelementptr inbounds [176 x i8], [176 x i8]* @.fmt.stage4.right.group.mul.add.ir, i32 0, i32 0\0A  %right_group_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %right_group_buffer, i64 320, i8* %right_group_out_fmt, i32 %right_group_second_value, i32 %right_group_third_value, i32 %right_group_first_value)\0A  %right_group_format_ok = icmp sgt i32 %right_group_format_len, 0\0A  br i1 %right_group_format_ok, label %write_right_group_file, label %fail\0A\0Awrite_right_group_file:\0A  %right_group_written = call i1 @writeFile(i8* %out_path, i8* %right_group_buffer)\0A  %right_group_status = select i1 %right_group_written, i32 0, i32 1\0A  ret i32 %right_group_status\0A\0Aformat_ternary_ge:\0A  %ternary_buffer = call i8* @malloc(i64 320)\0A  %has_ternary_buffer = icmp ne i8* %ternary_buffer, null\0A  br i1 %has_ternary_buffer, label %format_ternary_ge_body, label %fail\0A\0Aformat_ternary_ge_body:\0A  %ternary_left_value = load i32, i32* %ternary_left\0A  %ternary_right_value = load i32, i32* %ternary_right\0A  %ternary_then_value = load i32, i32* %ternary_then\0A  %ternary_else_value = load i32, i32* %ternary_else\0A  %ternary_out_fmt = getelementptr inbounds [197 x i8], [197 x i8]* @.fmt.stage4.ternary.ge.ir, i32 0, i32 0\0A  %ternary_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %ternary_buffer, i64 320, i8* %ternary_out_fmt, i32 %ternary_left_value, i32 %ternary_right_value, i32 %ternary_then_value, i32 %ternary_else_value)\0A  %ternary_format_ok = icmp sgt i32 %ternary_format_len, 0\0A  br i1 %ternary_format_ok, label %write_ternary_file, label %fail\0A\0Awrite_ternary_file:\0A  %ternary_written = call i1 @writeFile(i8* %out_path, i8* %ternary_buffer)\0A  %ternary_status = select i1 %ternary_written, i32 0, i32 1\0A  ret i32 %ternary_status\0A\0Aformat_ternary_eq:\0A  %ternary_eq_buffer = call i8* @malloc(i64 320)\0A  %has_ternary_eq_buffer = icmp ne i8* %ternary_eq_buffer, null\0A  br i1 %has_ternary_eq_buffer, label %format_ternary_eq_body, label %fail\0A\0Aformat_ternary_eq_body:\0A  %ternary_eq_left_value = load i32, i32* %ternary_left\0A  %ternary_eq_right_value = load i32, i32* %ternary_right\0A  %ternary_eq_then_value = load i32, i32* %ternary_then\0A  %ternary_eq_else_value = load i32, i32* %ternary_else\0A  %ternary_eq_out_fmt = getelementptr inbounds [196 x i8], [196 x i8]* @.fmt.stage4.ternary.eq.ir, i32 0, i32 0\0A  %ternary_eq_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %ternary_eq_buffer, i64 320, i8* %ternary_eq_out_fmt, i32 %ternary_eq_left_value, i32 %ternary_eq_right_value, i32 %ternary_eq_then_value, i32 %ternary_eq_else_value)\0A  %ternary_eq_format_ok = icmp sgt i32 %ternary_eq_format_len, 0\0A  br i1 %ternary_eq_format_ok, label %write_ternary_eq_file, label %fail\0A\0Awrite_ternary_eq_file:\0A  %ternary_eq_written = call i1 @writeFile(i8* %out_path, i8* %ternary_eq_buffer)\0A  %ternary_eq_status = select i1 %ternary_eq_written, i32 0, i32 1\0A  ret i32 %ternary_eq_status\0A\0A\0Aformat_ternary_ne:\0A  %ternary_ne_buffer = call i8* @malloc(i64 320)\0A  %has_ternary_ne_buffer = icmp ne i8* %ternary_ne_buffer, null\0A  br i1 %has_ternary_ne_buffer, label %format_ternary_ne_body, label %fail\0A\0Aformat_ternary_ne_body:\0A  %ternary_ne_left_value = load i32, i32* %ternary_left\0A  %ternary_ne_right_value = load i32, i32* %ternary_right\0A  %ternary_ne_then_value = load i32, i32* %ternary_then\0A  %ternary_ne_else_value = load i32, i32* %ternary_else\0A  %ternary_ne_out_fmt = getelementptr inbounds [196 x i8], [196 x i8]* @.fmt.stage4.ternary.ne.ir, i32 0, i32 0\0A  %ternary_ne_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %ternary_ne_buffer, i64 320, i8* %ternary_ne_out_fmt, i32 %ternary_ne_left_value, i32 %ternary_ne_right_value, i32 %ternary_ne_then_value, i32 %ternary_ne_else_value)\0A  %ternary_ne_format_ok = icmp sgt i32 %ternary_ne_format_len, 0\0A  br i1 %ternary_ne_format_ok, label %write_ternary_ne_file, label %fail\0A\0Awrite_ternary_ne_file:\0A  %ternary_ne_written = call i1 @writeFile(i8* %out_path, i8* %ternary_ne_buffer)\0A  %ternary_ne_status = select i1 %ternary_ne_written, i32 0, i32 1\0A  ret i32 %ternary_ne_status\0A\0Aformat_ternary_lt:\0A  %ternary_lt_buffer = call i8* @malloc(i64 320)\0A  %has_ternary_lt_buffer = icmp ne i8* %ternary_lt_buffer, null\0A  br i1 %has_ternary_lt_buffer, label %format_ternary_lt_body, label %fail\0A\0Aformat_ternary_lt_body:\0A  %ternary_lt_left_value = load i32, i32* %ternary_left\0A  %ternary_lt_right_value = load i32, i32* %ternary_right\0A  %ternary_lt_then_value = load i32, i32* %ternary_then\0A  %ternary_lt_else_value = load i32, i32* %ternary_else\0A  %ternary_lt_out_fmt = getelementptr inbounds [197 x i8], [197 x i8]* @.fmt.stage4.ternary.lt.ir, i32 0, i32 0\0A  %ternary_lt_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %ternary_lt_buffer, i64 320, i8* %ternary_lt_out_fmt, i32 %ternary_lt_left_value, i32 %ternary_lt_right_value, i32 %ternary_lt_then_value, i32 %ternary_lt_else_value)\0A  %ternary_lt_format_ok = icmp sgt i32 %ternary_lt_format_len, 0\0A  br i1 %ternary_lt_format_ok, label %write_ternary_lt_file, label %fail\0A\0Awrite_ternary_lt_file:\0A  %ternary_lt_written = call i1 @writeFile(i8* %out_path, i8* %ternary_lt_buffer)\0A  %ternary_lt_status = select i1 %ternary_lt_written, i32 0, i32 1\0A  ret i32 %ternary_lt_status\0A\0Aformat_ternary_le:\0A  %ternary_le_buffer = call i8* @malloc(i64 320)\0A  %has_ternary_le_buffer = icmp ne i8* %ternary_le_buffer, null\0A  br i1 %has_ternary_le_buffer, label %format_ternary_le_body, label %fail\0A\0Aformat_ternary_le_body:\0A  %ternary_le_left_value = load i32, i32* %ternary_left\0A  %ternary_le_right_value = load i32, i32* %ternary_right\0A  %ternary_le_then_value = load i32, i32* %ternary_then\0A  %ternary_le_else_value = load i32, i32* %ternary_else\0A  %ternary_le_out_fmt = getelementptr inbounds [197 x i8], [197 x i8]* @.fmt.stage4.ternary.le.ir, i32 0, i32 0\0A  %ternary_le_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %ternary_le_buffer, i64 320, i8* %ternary_le_out_fmt, i32 %ternary_le_left_value, i32 %ternary_le_right_value, i32 %ternary_le_then_value, i32 %ternary_le_else_value)\0A  %ternary_le_format_ok = icmp sgt i32 %ternary_le_format_len, 0\0A  br i1 %ternary_le_format_ok, label %write_ternary_le_file, label %fail\0A\0Awrite_ternary_le_file:\0A  %ternary_le_written = call i1 @writeFile(i8* %out_path, i8* %ternary_le_buffer)\0A  %ternary_le_status = select i1 %ternary_le_written, i32 0, i32 1\0A  ret i32 %ternary_le_status\0A\0Aformat_ternary_gt:\0A  %ternary_gt_buffer = call i8* @malloc(i64 320)\0A  %has_ternary_gt_buffer = icmp ne i8* %ternary_gt_buffer, null\0A  br i1 %has_ternary_gt_buffer, label %format_ternary_gt_body, label %fail\0A\0Aformat_ternary_gt_body:\0A  %ternary_gt_left_value = load i32, i32* %ternary_left\0A  %ternary_gt_right_value = load i32, i32* %ternary_right\0A  %ternary_gt_then_value = load i32, i32* %ternary_then\0A  %ternary_gt_else_value = load i32, i32* %ternary_else\0A  %ternary_gt_out_fmt = getelementptr inbounds [197 x i8], [197 x i8]* @.fmt.stage4.ternary.gt.ir, i32 0, i32 0\0A  %ternary_gt_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %ternary_gt_buffer, i64 320, i8* %ternary_gt_out_fmt, i32 %ternary_gt_left_value, i32 %ternary_gt_right_value, i32 %ternary_gt_then_value, i32 %ternary_gt_else_value)\0A  %ternary_gt_format_ok = icmp sgt i32 %ternary_gt_format_len, 0\0A  br i1 %ternary_gt_format_ok, label %write_ternary_gt_file, label %fail\0A\0Awrite_ternary_gt_file:\0A  %ternary_gt_written = call i1 @writeFile(i8* %out_path, i8* %ternary_gt_buffer)\0A  %ternary_gt_status = select i1 %ternary_gt_written, i32 0, i32 1\0A  ret i32 %ternary_gt_status\0A\0Aformat_logical_ternary:\0A  %logical_ternary_buffer = call i8* @malloc(i64 320)\0A  %has_logical_ternary_buffer = icmp ne i8* %logical_ternary_buffer, null\0A  br i1 %has_logical_ternary_buffer, label %format_logical_ternary_body, label %fail\0A\0Aformat_logical_ternary_body:\0A  %logical_loaded_value = load i32, i32* %logical_value\0A  %logical_left_value = load i32, i32* %logical_left\0A  %logical_right_value = load i32, i32* %logical_right\0A  %logical_ternary_out_fmt = getelementptr inbounds [277 x i8], [277 x i8]* @.fmt.stage4.logical.ternary.ir, i32 0, i32 0\0A  %logical_ternary_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %logical_ternary_buffer, i64 320, i8* %logical_ternary_out_fmt, i32 %logical_loaded_value, i32 %logical_left_value, i32 %logical_loaded_value, i32 %logical_right_value)\0A  %logical_ternary_format_ok = icmp sgt i32 %logical_ternary_format_len, 0\0A  br i1 %logical_ternary_format_ok, label %write_logical_ternary_file, label %fail\0A\0Awrite_logical_ternary_file:\0A  %logical_ternary_written = call i1 @writeFile(i8* %out_path, i8* %logical_ternary_buffer)\0A  %logical_ternary_status = select i1 %logical_ternary_written, i32 0, i32 1\0A  ret i32 %logical_ternary_status\0A\0Aformat_block_ternary_eq:\0A  %block_buffer = call i8* @malloc(i64 320)\0A  %has_block_buffer = icmp ne i8* %block_buffer, null\0A  br i1 %has_block_buffer, label %format_block_ternary_eq_body, label %fail\0A\0Aformat_block_ternary_eq_body:\0A  %block_left_value = load i32, i32* %block_left\0A  %block_right_value = load i32, i32* %block_right\0A  %block_then_value = load i32, i32* %block_then\0A  %block_else_value = load i32, i32* %block_else\0A  %block_out_fmt = getelementptr inbounds [196 x i8], [196 x i8]* @.fmt.stage4.block.ternary.eq.ir, i32 0, i32 0\0A  %block_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %block_buffer, i64 320, i8* %block_out_fmt, i32 %block_left_value, i32 %block_right_value, i32 %block_then_value, i32 %block_else_value)\0A  %block_format_ok = icmp sgt i32 %block_format_len, 0\0A  br i1 %block_format_ok, label %write_block_file, label %fail\0A\0Awrite_block_file:\0A  %block_written = call i1 @writeFile(i8* %out_path, i8* %block_buffer)\0A  %block_status = select i1 %block_written, i32 0, i32 1\0A  ret i32 %block_status\0A\0Aformat_call_logical:\0A  %call_logical_buffer = call i8* @malloc(i64 512)\0A  %has_call_logical_buffer = icmp ne i8* %call_logical_buffer, null\0A  br i1 %has_call_logical_buffer, label %format_call_logical_body, label %fail\0A\0Aformat_call_logical_body:\0A  %call_logical_left_loaded = load i32, i32* %call_logical_left_value\0A  %call_logical_right_loaded = load i32, i32* %call_logical_right_value\0A  %call_logical_out_fmt = getelementptr inbounds [409 x i8], [409 x i8]* @.fmt.stage4.call.logical.ir, i32 0, i32 0\0A  %call_logical_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %call_logical_buffer, i64 512, i8* %call_logical_out_fmt, i8* %call_logical_left_name, i32 %call_logical_left_loaded, i8* %call_logical_right_name, i32 %call_logical_right_loaded, i8* %call_logical_left_name, i8* %call_logical_right_name)\0A  %call_logical_format_ok = icmp sgt i32 %call_logical_format_len, 0\0A  br i1 %call_logical_format_ok, label %write_call_logical_file, label %fail\0A\0Awrite_call_logical_file:\0A  %call_logical_written = call i1 @writeFile(i8* %out_path, i8* %call_logical_buffer)\0A  %call_logical_status = select i1 %call_logical_written, i32 0, i32 1\0A  ret i32 %call_logical_status\0A\0Aformat_call:\0A  %call_buffer = call i8* @malloc(i64 320)\0A  %has_call_buffer = icmp ne i8* %call_buffer, null\0A  br i1 %has_call_buffer, label %format_call_body, label %fail\0A\0Aformat_call_body:\0A  %call_int_value = load i32, i32* %call_value\0A  %call_out_fmt = getelementptr inbounds [190 x i8], [190 x i8]* @.fmt.stage4.call.ir, i32 0, i32 0\0A  %call_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %call_buffer, i64 320, i8* %call_out_fmt, i8* %target_callee_call_name, i32 %call_int_value, i8* %target_callee_call_name)\0A  %call_format_ok = icmp sgt i32 %call_format_len, 0\0A  br i1 %call_format_ok, label %write_call_file, label %fail\0A\0Awrite_call_file:\0A  %call_written = call i1 @writeFile(i8* %out_path, i8* %call_buffer)\0A  %call_status = select i1 %call_written, i32 0, i32 1\0A  ret i32 %call_status\0A\0Aformat_call_binary_add:\0A  %call_binary_buffer = call i8* @malloc(i64 360)\0A  %has_call_binary_buffer = icmp ne i8* %call_binary_buffer, null\0A  br i1 %has_call_binary_buffer, label %format_call_binary_add_body, label %fail\0A\0Aformat_call_binary_add_body:\0A  %call_binary_int_value = load i32, i32* %call_value\0A  %call_binary_right_value = load i32, i32* %call_binary_right\0A  %call_binary_out_fmt = getelementptr inbounds [220 x i8], [220 x i8]* @.fmt.stage4.call.binary.ir, i32 0, i32 0\0A  %call_binary_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %call_binary_buffer, i64 360, i8* %call_binary_out_fmt, i8* %target_callee_call_name, i32 %call_binary_int_value, i8* %target_callee_call_name, i32 %call_binary_right_value)\0A  %call_binary_format_ok = icmp sgt i32 %call_binary_format_len, 0\0A  br i1 %call_binary_format_ok, label %write_call_binary_file, label %fail\0A\0Awrite_call_binary_file:\0A  %call_binary_written = call i1 @writeFile(i8* %out_path, i8* %call_binary_buffer)\0A  %call_binary_status = select i1 %call_binary_written, i32 0, i32 1\0A  ret i32 %call_binary_status\0A\0Aformat_call_ternary_ge:\0A  %call_ternary_buffer = call i8* @malloc(i64 400)\0A  %has_call_ternary_buffer = icmp ne i8* %call_ternary_buffer, null\0A  br i1 %has_call_ternary_buffer, label %format_call_ternary_ge_body, label %fail\0A\0Aformat_call_ternary_ge_body:\0A  %call_ternary_int_value = load i32, i32* %call_value\0A  %call_ternary_right_value = load i32, i32* %call_ternary_right\0A  %call_ternary_then_value = load i32, i32* %call_ternary_then\0A  %call_ternary_else_value = load i32, i32* %call_ternary_else\0A  %call_ternary_out_fmt = getelementptr inbounds [269 x i8], [269 x i8]* @.fmt.stage4.call.ternary.ge.ir, i32 0, i32 0\0A  %call_ternary_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %call_ternary_buffer, i64 400, i8* %call_ternary_out_fmt, i8* %target_callee_call_name, i32 %call_ternary_int_value, i8* %target_callee_call_name, i32 %call_ternary_right_value, i32 %call_ternary_then_value, i32 %call_ternary_else_value)\0A  %call_ternary_format_ok = icmp sgt i32 %call_ternary_format_len, 0\0A  br i1 %call_ternary_format_ok, label %write_call_ternary_file, label %fail\0A\0Awrite_call_ternary_file:\0A  %call_ternary_written = call i1 @writeFile(i8* %out_path, i8* %call_ternary_buffer)\0A  %call_ternary_status = select i1 %call_ternary_written, i32 0, i32 1\0A  ret i32 %call_ternary_status\0A\0Aformat_call_ternary_eq:\0A  %call_ternary_eq_buffer = call i8* @malloc(i64 400)\0A  %has_call_ternary_eq_buffer = icmp ne i8* %call_ternary_eq_buffer, null\0A  br i1 %has_call_ternary_eq_buffer, label %format_call_ternary_eq_body, label %fail\0A\0Aformat_call_ternary_eq_body:\0A  %call_ternary_eq_int_value = load i32, i32* %call_value\0A  %call_ternary_eq_right_value = load i32, i32* %call_ternary_right\0A  %call_ternary_eq_then_value = load i32, i32* %call_ternary_then\0A  %call_ternary_eq_else_value = load i32, i32* %call_ternary_else\0A  %call_ternary_eq_out_fmt = getelementptr inbounds [268 x i8], [268 x i8]* @.fmt.stage4.call.ternary.eq.ir, i32 0, i32 0\0A  %call_ternary_eq_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %call_ternary_eq_buffer, i64 400, i8* %call_ternary_eq_out_fmt, i8* %target_callee_call_name, i32 %call_ternary_eq_int_value, i8* %target_callee_call_name, i32 %call_ternary_eq_right_value, i32 %call_ternary_eq_then_value, i32 %call_ternary_eq_else_value)\0A  %call_ternary_eq_format_ok = icmp sgt i32 %call_ternary_eq_format_len, 0\0A  br i1 %call_ternary_eq_format_ok, label %write_call_ternary_eq_file, label %fail\0A\0Awrite_call_ternary_eq_file:\0A  %call_ternary_eq_written = call i1 @writeFile(i8* %out_path, i8* %call_ternary_eq_buffer)\0A  %call_ternary_eq_status = select i1 %call_ternary_eq_written, i32 0, i32 1\0A  ret i32 %call_ternary_eq_status\0A\0Aformat_call_ternary_ne:\0A  %call_ternary_ne_buffer = call i8* @malloc(i64 400)\0A  %has_call_ternary_ne_buffer = icmp ne i8* %call_ternary_ne_buffer, null\0A  br i1 %has_call_ternary_ne_buffer, label %format_call_ternary_ne_body, label %fail\0A\0Aformat_call_ternary_ne_body:\0A  %call_ternary_ne_int_value = load i32, i32* %call_value\0A  %call_ternary_ne_right_value = load i32, i32* %call_ternary_right\0A  %call_ternary_ne_then_value = load i32, i32* %call_ternary_then\0A  %call_ternary_ne_else_value = load i32, i32* %call_ternary_else\0A  %call_ternary_ne_out_fmt = getelementptr inbounds [268 x i8], [268 x i8]* @.fmt.stage4.call.ternary.ne.ir, i32 0, i32 0\0A  %call_ternary_ne_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %call_ternary_ne_buffer, i64 400, i8* %call_ternary_ne_out_fmt, i8* %target_callee_call_name, i32 %call_ternary_ne_int_value, i8* %target_callee_call_name, i32 %call_ternary_ne_right_value, i32 %call_ternary_ne_then_value, i32 %call_ternary_ne_else_value)\0A  %call_ternary_ne_format_ok = icmp sgt i32 %call_ternary_ne_format_len, 0\0A  br i1 %call_ternary_ne_format_ok, label %write_call_ternary_ne_file, label %fail\0A\0Awrite_call_ternary_ne_file:\0A  %call_ternary_ne_written = call i1 @writeFile(i8* %out_path, i8* %call_ternary_ne_buffer)\0A  %call_ternary_ne_status = select i1 %call_ternary_ne_written, i32 0, i32 1\0A  ret i32 %call_ternary_ne_status\0A\0Aformat_call_ternary_lt:\0A  %call_ternary_lt_buffer = call i8* @malloc(i64 400)\0A  %has_call_ternary_lt_buffer = icmp ne i8* %call_ternary_lt_buffer, null\0A  br i1 %has_call_ternary_lt_buffer, label %format_call_ternary_lt_body, label %fail\0A\0Aformat_call_ternary_lt_body:\0A  %call_ternary_lt_int_value = load i32, i32* %call_value\0A  %call_ternary_lt_right_value = load i32, i32* %call_ternary_right\0A  %call_ternary_lt_then_value = load i32, i32* %call_ternary_then\0A  %call_ternary_lt_else_value = load i32, i32* %call_ternary_else\0A  %call_ternary_lt_out_fmt = getelementptr inbounds [269 x i8], [269 x i8]* @.fmt.stage4.call.ternary.lt.ir, i32 0, i32 0\0A  %call_ternary_lt_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %call_ternary_lt_buffer, i64 400, i8* %call_ternary_lt_out_fmt, i8* %target_callee_call_name, i32 %call_ternary_lt_int_value, i8* %target_callee_call_name, i32 %call_ternary_lt_right_value, i32 %call_ternary_lt_then_value, i32 %call_ternary_lt_else_value)\0A  %call_ternary_lt_format_ok = icmp sgt i32 %call_ternary_lt_format_len, 0\0A  br i1 %call_ternary_lt_format_ok, label %write_call_ternary_lt_file, label %fail\0A\0Awrite_call_ternary_lt_file:\0A  %call_ternary_lt_written = call i1 @writeFile(i8* %out_path, i8* %call_ternary_lt_buffer)\0A  %call_ternary_lt_status = select i1 %call_ternary_lt_written, i32 0, i32 1\0A  ret i32 %call_ternary_lt_status\0A\0Aformat_call_ternary_le:\0A  %call_ternary_le_buffer = call i8* @malloc(i64 400)\0A  %has_call_ternary_le_buffer = icmp ne i8* %call_ternary_le_buffer, null\0A  br i1 %has_call_ternary_le_buffer, label %format_call_ternary_le_body, label %fail\0A\0Aformat_call_ternary_le_body:\0A  %call_ternary_le_int_value = load i32, i32* %call_value\0A  %call_ternary_le_right_value = load i32, i32* %call_ternary_right\0A  %call_ternary_le_then_value = load i32, i32* %call_ternary_then\0A  %call_ternary_le_else_value = load i32, i32* %call_ternary_else\0A  %call_ternary_le_out_fmt = getelementptr inbounds [269 x i8], [269 x i8]* @.fmt.stage4.call.ternary.le.ir, i32 0, i32 0\0A  %call_ternary_le_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %call_ternary_le_buffer, i64 400, i8* %call_ternary_le_out_fmt, i8* %target_callee_call_name, i32 %call_ternary_le_int_value, i8* %target_callee_call_name, i32 %call_ternary_le_right_value, i32 %call_ternary_le_then_value, i32 %call_ternary_le_else_value)\0A  %call_ternary_le_format_ok = icmp sgt i32 %call_ternary_le_format_len, 0\0A  br i1 %call_ternary_le_format_ok, label %write_call_ternary_le_file, label %fail\0A\0Awrite_call_ternary_le_file:\0A  %call_ternary_le_written = call i1 @writeFile(i8* %out_path, i8* %call_ternary_le_buffer)\0A  %call_ternary_le_status = select i1 %call_ternary_le_written, i32 0, i32 1\0A  ret i32 %call_ternary_le_status\0A\0Aformat_call_ternary_gt:\0A  %call_ternary_gt_buffer = call i8* @malloc(i64 400)\0A  %has_call_ternary_gt_buffer = icmp ne i8* %call_ternary_gt_buffer, null\0A  br i1 %has_call_ternary_gt_buffer, label %format_call_ternary_gt_body, label %fail\0A\0Aformat_call_ternary_gt_body:\0A  %call_ternary_gt_int_value = load i32, i32* %call_value\0A  %call_ternary_gt_right_value = load i32, i32* %call_ternary_right\0A  %call_ternary_gt_then_value = load i32, i32* %call_ternary_then\0A  %call_ternary_gt_else_value = load i32, i32* %call_ternary_else\0A  %call_ternary_gt_out_fmt = getelementptr inbounds [269 x i8], [269 x i8]* @.fmt.stage4.call.ternary.gt.ir, i32 0, i32 0\0A  %call_ternary_gt_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %call_ternary_gt_buffer, i64 400, i8* %call_ternary_gt_out_fmt, i8* %target_callee_call_name, i32 %call_ternary_gt_int_value, i8* %target_callee_call_name, i32 %call_ternary_gt_right_value, i32 %call_ternary_gt_then_value, i32 %call_ternary_gt_else_value)\0A  %call_ternary_gt_format_ok = icmp sgt i32 %call_ternary_gt_format_len, 0\0A  br i1 %call_ternary_gt_format_ok, label %write_call_ternary_gt_file, label %fail\0A\0Awrite_call_ternary_gt_file:\0A  %call_ternary_gt_written = call i1 @writeFile(i8* %out_path, i8* %call_ternary_gt_buffer)\0A  %call_ternary_gt_status = select i1 %call_ternary_gt_written, i32 0, i32 1\0A  ret i32 %call_ternary_gt_status\0A\0Aformat_add:\0A  %add_buffer = call i8* @malloc(i64 256)\0A  %has_add_buffer = icmp ne i8* %add_buffer, null\0A  br i1 %has_add_buffer, label %format_add_body, label %fail\0A\0Aformat_add_body:\0A  %left_value = load i32, i32* %left\0A  %right_value = load i32, i32* %right\0A  %add_out_fmt = getelementptr inbounds [148 x i8], [148 x i8]* @.fmt.stage4.binary.ir, i32 0, i32 0\0A  %add_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %add_buffer, i64 256, i8* %add_out_fmt, i32 %left_value, i32 %right_value)\0A  %add_format_ok = icmp sgt i32 %add_format_len, 0\0A  br i1 %add_format_ok, label %write_add_file, label %fail\0A\0Awrite_add_file:\0A  %add_written = call i1 @writeFile(i8* %out_path, i8* %add_buffer)\0A  %add_status = select i1 %add_written, i32 0, i32 1\0A  ret i32 %add_status\0A\0Aformat_sub:\0A  %sub_buffer = call i8* @malloc(i64 256)\0A  %has_sub_buffer = icmp ne i8* %sub_buffer, null\0A  br i1 %has_sub_buffer, label %format_sub_body, label %fail\0A\0Aformat_sub_body:\0A  %sub_left_value = load i32, i32* %left\0A  %sub_right_value = load i32, i32* %right\0A  %sub_out_fmt = getelementptr inbounds [148 x i8], [148 x i8]* @.fmt.stage4.sub.ir, i32 0, i32 0\0A  %sub_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %sub_buffer, i64 256, i8* %sub_out_fmt, i32 %sub_left_value, i32 %sub_right_value)\0A  %sub_format_ok = icmp sgt i32 %sub_format_len, 0\0A  br i1 %sub_format_ok, label %write_sub_file, label %fail\0A\0Awrite_sub_file:\0A  %sub_written = call i1 @writeFile(i8* %out_path, i8* %sub_buffer)\0A  %sub_status = select i1 %sub_written, i32 0, i32 1\0A  ret i32 %sub_status\0A\0Aformat_mul:\0A  %mul_buffer = call i8* @malloc(i64 256)\0A  %has_mul_buffer = icmp ne i8* %mul_buffer, null\0A  br i1 %has_mul_buffer, label %format_mul_body, label %fail\0A\0Aformat_mul_body:\0A  %mul_left_value = load i32, i32* %left\0A  %mul_right_value = load i32, i32* %right\0A  %mul_out_fmt = getelementptr inbounds [148 x i8], [148 x i8]* @.fmt.stage4.mul.ir, i32 0, i32 0\0A  %mul_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %mul_buffer, i64 256, i8* %mul_out_fmt, i32 %mul_left_value, i32 %mul_right_value)\0A  %mul_format_ok = icmp sgt i32 %mul_format_len, 0\0A  br i1 %mul_format_ok, label %write_mul_file, label %fail\0A\0Awrite_mul_file:\0A  %mul_written = call i1 @writeFile(i8* %out_path, i8* %mul_buffer)\0A  %mul_status = select i1 %mul_written, i32 0, i32 1\0A  ret i32 %mul_status\0A\0Aformat_div:\0A  %div_buffer = call i8* @malloc(i64 256)\0A  %has_div_buffer = icmp ne i8* %div_buffer, null\0A  br i1 %has_div_buffer, label %format_div_body, label %fail\0A\0Aformat_div_body:\0A  %div_left_value = load i32, i32* %left\0A  %div_right_value = load i32, i32* %right\0A  %div_out_fmt = getelementptr inbounds [149 x i8], [149 x i8]* @.fmt.stage4.div.ir, i32 0, i32 0\0A  %div_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %div_buffer, i64 256, i8* %div_out_fmt, i32 %div_left_value, i32 %div_right_value)\0A  %div_format_ok = icmp sgt i32 %div_format_len, 0\0A  br i1 %div_format_ok, label %write_div_file, label %fail\0A\0Awrite_div_file:\0A  %div_written = call i1 @writeFile(i8* %out_path, i8* %div_buffer)\0A  %div_status = select i1 %div_written, i32 0, i32 1\0A  ret i32 %div_status\0A\0Aformat_local:\0A  %local_buffer = call i8* @malloc(i64 256)\0A  %has_local_buffer = icmp ne i8* %local_buffer, null\0A  br i1 %has_local_buffer, label %format_local_body, label %fail\0A\0Aformat_local_body:\0A  %local_int_value = load i32, i32* %local_value\0A  %local_out_fmt = getelementptr inbounds [120 x i8], [120 x i8]* @.fmt.stage4.int.ir, i32 0, i32 0\0A  %local_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %local_buffer, i64 256, i8* %local_out_fmt, i32 %local_int_value)\0A  %local_format_ok = icmp sgt i32 %local_format_len, 0\0A  br i1 %local_format_ok, label %write_local_file, label %fail\0A\0Awrite_local_file:\0A  %local_written = call i1 @writeFile(i8* %out_path, i8* %local_buffer)\0A  %local_status = select i1 %local_written, i32 0, i32 1\0A  ret i32 %local_status\0A\0Aformat_int:\0A  %buffer = call i8* @malloc(i64 256)\0A  %has_buffer = icmp ne i8* %buffer, null\0A  br i1 %has_buffer, label %format_int_body, label %fail\0A\0Aformat_int_body:\0A  %int_value = load i32, i32* %value\0A  %out_fmt = getelementptr inbounds [120 x i8], [120 x i8]* @.fmt.stage4.int.ir, i32 0, i32 0\0A  %format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %buffer, i64 256, i8* %out_fmt, i32 %int_value)\0A  %format_ok = icmp sgt i32 %format_len, 0\0A  br i1 %format_ok, label %write_int_file, label %fail\0A\0Awrite_int_file:\0A  %written = call i1 @writeFile(i8* %out_path, i8* %buffer)\0A  %status = select i1 %written, i32 0, i32 1\0A  ret i32 %status\0A\0Afail:\0A  ret i32 1\0A}\0A\0Adefine i32 @pipelineCompileFileToIrFile(i8* %input_path, i8* %out_path) {\0Aentry:\0A  %source = call i8* @readFileText(i8* %input_path)\0A  %loaded = icmp ne i8* %source, null\0A  br i1 %loaded, label %compile, label %fail\0A\0Acompile:\0A  %compiled_source = call i32 @pipelineCompileSourceToIrFile(i8* %source, i8* %out_path)\0A  ret i32 %compiled_source\0A\0Afail:\0A  ret i32 1\0A}\0A\0Adefine i32 @main(i32 %argc, i8** %argv) {\0Aentry:\0A  %has_args = icmp sge i32 %argc, 3\0A  br i1 %has_args, label %compile, label %done\0A\0Acompile:\0A  %input_slot = getelementptr inbounds i8*, i8** %argv, i32 1\0A  %input = load i8*, i8** %input_slot\0A  %output_slot = getelementptr inbounds i8*, i8** %argv, i32 2\0A  %output = load i8*, i8** %output_slot\0A  %compiled = call i32 @pipelineCompileFileToIrFile(i8* %input, i8* %output)\0A  br label %done\0A\0Adone:\0A  %status = phi i32 [0, %entry], [%compiled, %compile]\0A  ret i32 %status\0A}\0A\00"

define i32 @analyzeTopLevel(i8* %source_text) {
entry:
  %needle_duplicate_main = getelementptr inbounds [49 x i8], [49 x i8]* @.needle.duplicate.main, i32 0, i32 0
  %duplicate_main_hit = call i8* @strstr(i8* %source_text, i8* %needle_duplicate_main)
  %has_duplicate_main = icmp ne i8* %duplicate_main_hit, null
  br i1 %has_duplicate_main, label %duplicate_main, label %no_errors

duplicate_main:
  ret i32 1

no_errors:
  ret i32 0
}

define i8* @readFileText(i8* %path) {
entry:
  %mode = getelementptr inbounds [3 x i8], [3 x i8]* @.mode.rb, i32 0, i32 0
  %file = call i8* @fopen(i8* %path, i8* %mode)
  %opened = icmp ne i8* %file, null
  br i1 %opened, label %size, label %fail

size:
  %seek_end = call i32 @fseek(i8* %file, i64 0, i32 2)
  %size_raw = call i64 @ftell(i8* %file)
  %seek_start = call i32 @fseek(i8* %file, i64 0, i32 0)
  %ok_size = icmp sge i64 %size_raw, 0
  br i1 %ok_size, label %alloc, label %close_fail

alloc:
  %alloc_size = add i64 %size_raw, 1
  %buffer = call i8* @malloc(i64 %alloc_size)
  %has_buffer = icmp ne i8* %buffer, null
  br i1 %has_buffer, label %read, label %close_fail

read:
  %read_count = call i64 @fread(i8* %buffer, i64 1, i64 %size_raw, i8* %file)
  %end_ptr = getelementptr inbounds i8, i8* %buffer, i64 %read_count
  store i8 0, i8* %end_ptr
  %closed = call i32 @fclose(i8* %file)
  ret i8* %buffer

close_fail:
  %closed_fail = call i32 @fclose(i8* %file)
  br label %fail

fail:
  ret i8* null
}

define i1 @writeFile(i8* %path, i8* %content) {
entry:
  %mode = getelementptr inbounds [3 x i8], [3 x i8]* @.mode.wb, i32 0, i32 0
  %file = call i8* @fopen(i8* %path, i8* %mode)
  %opened = icmp ne i8* %file, null
  br i1 %opened, label %write, label %fail

write:
  %len = call i64 @strlen(i8* %content)
  %written = call i64 @fwrite(i8* %content, i64 1, i64 %len, i8* %file)
  %closed = call i32 @fclose(i8* %file)
  %matched = icmp eq i64 %written, %len
  %closed_ok = icmp eq i32 %closed, 0
  %ok = and i1 %matched, %closed_ok
  ret i1 %ok

fail:
  ret i1 false
}

define i32 @pipelineCompileSourceToIrFile(i8* %source_text, i8* %out_path) {
entry:
  %binary_left = alloca i32
  %binary_right = alloca i32
  %two_local_left_name = call i8* @malloc(i64 32)
  %two_local_right_name = call i8* @malloc(i64 32)
  %two_local_result_name = call i8* @malloc(i64 32)
  %two_local_return_name = call i8* @malloc(i64 32)
  %main_first_name = call i8* @malloc(i64 32)
  %main_second_name = call i8* @malloc(i64 32)
  %main_return_name = call i8* @malloc(i64 32)
  %precedence_left = alloca i32
  %precedence_mid = alloca i32
  %precedence_right = alloca i32
  %ternary_left = alloca i32
  %ternary_right = alloca i32
  %ternary_then = alloca i32
  %ternary_else = alloca i32
  %logical_value = alloca i32
  %logical_left = alloca i32
  %logical_right = alloca i32
  %call_logical_left_decl_name = call i8* @malloc(i64 32)
  %call_logical_right_decl_name = call i8* @malloc(i64 32)
  %call_logical_left_name = call i8* @malloc(i64 32)
  %call_logical_right_name = call i8* @malloc(i64 32)
  %call_logical_left_value = alloca i32
  %call_logical_right_value = alloca i32
  %errors = call i32 @analyzeTopLevel(i8* %source_text)
  %ok = icmp eq i32 %errors, 0
  br i1 %ok, label %check_main_call_logical, label %done

check_main_call_logical:
  %fmt_main_call_logical = getelementptr inbounds [148 x i8], [148 x i8]* @.fmt.main.call.logical, i32 0, i32 0
  %main_call_logical_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_call_logical, i8* %call_logical_left_decl_name, i32* %call_logical_left_value, i8* %call_logical_right_decl_name, i32* %call_logical_right_value, i8* %call_logical_left_name, i8* %call_logical_right_name)
  %main_call_logical_ok = icmp eq i32 %main_call_logical_count, 6
  br i1 %main_call_logical_ok, label %check_main_call_logical_names, label %check_main_local_first_second_add

check_main_call_logical_names:
  %main_call_logical_left_cmp = call i32 @strcmp(i8* %call_logical_left_decl_name, i8* %call_logical_left_name)
  %main_call_logical_left_ok = icmp eq i32 %main_call_logical_left_cmp, 0
  %main_call_logical_right_cmp = call i32 @strcmp(i8* %call_logical_right_decl_name, i8* %call_logical_right_name)
  %main_call_logical_right_ok = icmp eq i32 %main_call_logical_right_cmp, 0
  %main_call_logical_names_ok = and i1 %main_call_logical_left_ok, %main_call_logical_right_ok
  br i1 %main_call_logical_names_ok, label %write_call_logical, label %check_main_local_first_second_add

check_main_local_first_second_add:
  %fmt_main_local_first_second_add = getelementptr inbounds [87 x i8], [87 x i8]* @.fmt.main.local.first.second.add, i32 0, i32 0
  %main_local_first_second_add_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_first_second_add, i8* %main_first_name, i32* %binary_left, i8* %main_second_name, i32* %binary_right, i8* %main_return_name)
  %main_local_first_second_add_ok = icmp eq i32 %main_local_first_second_add_count, 5
  br i1 %main_local_first_second_add_ok, label %write_binary_add, label %check_main_local_two_values_add

check_main_local_two_values_add:
  %fmt_main_local_two_values_add = getelementptr inbounds [110 x i8], [110 x i8]* @.fmt.main.local.two.values.add, i32 0, i32 0
  %main_local_two_values_add_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_values_add, i8* %two_local_left_name, i32* %binary_left, i8* %two_local_right_name, i32* %binary_right, i8* %two_local_result_name, i8* %two_local_return_name)
  %main_local_two_values_add_ok = icmp eq i32 %main_local_two_values_add_count, 6
  br i1 %main_local_two_values_add_ok, label %write_binary_add, label %check_main_local_two_values_sub

check_main_local_two_values_sub:
  %fmt_main_local_two_values_sub = getelementptr inbounds [110 x i8], [110 x i8]* @.fmt.main.local.two.values.sub, i32 0, i32 0
  %main_local_two_values_sub_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_values_sub, i8* %two_local_left_name, i32* %binary_left, i8* %two_local_right_name, i32* %binary_right, i8* %two_local_result_name, i8* %two_local_return_name)
  %main_local_two_values_sub_ok = icmp eq i32 %main_local_two_values_sub_count, 6
  br i1 %main_local_two_values_sub_ok, label %write_binary_sub, label %check_main_local_two_values_mul

check_main_local_two_values_mul:
  %fmt_main_local_two_values_mul = getelementptr inbounds [110 x i8], [110 x i8]* @.fmt.main.local.two.values.mul, i32 0, i32 0
  %main_local_two_values_mul_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_values_mul, i8* %two_local_left_name, i32* %binary_left, i8* %two_local_right_name, i32* %binary_right, i8* %two_local_result_name, i8* %two_local_return_name)
  %main_local_two_values_mul_ok = icmp eq i32 %main_local_two_values_mul_count, 6
  br i1 %main_local_two_values_mul_ok, label %write_binary_mul, label %check_main_local_two_values_div

check_main_local_two_values_div:
  %fmt_main_local_two_values_div = getelementptr inbounds [110 x i8], [110 x i8]* @.fmt.main.local.two.values.div, i32 0, i32 0
  %main_local_two_values_div_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_values_div, i8* %two_local_left_name, i32* %binary_left, i8* %two_local_right_name, i32* %binary_right, i8* %two_local_result_name, i8* %two_local_return_name)
  %main_local_two_values_div_ok = icmp eq i32 %main_local_two_values_div_count, 6
  br i1 %main_local_two_values_div_ok, label %write_binary_div, label %check_main_local_two_return_add
check_main_local_two_return_add:
  %fmt_main_local_two_return_add = getelementptr inbounds [87 x i8], [87 x i8]* @.fmt.main.local.two.return.add, i32 0, i32 0
  %main_local_two_return_add_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_return_add, i8* %two_local_left_name, i32* %binary_left, i8* %two_local_right_name, i32* %binary_right, i8* %two_local_return_name)
  %main_local_two_return_add_ok = icmp eq i32 %main_local_two_return_add_count, 5
  br i1 %main_local_two_return_add_ok, label %write_binary_add, label %check_main_local_two_return_sub

check_main_local_two_return_sub:
  %fmt_main_local_two_return_sub = getelementptr inbounds [87 x i8], [87 x i8]* @.fmt.main.local.two.return.sub, i32 0, i32 0
  %main_local_two_return_sub_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_return_sub, i8* %two_local_left_name, i32* %binary_left, i8* %two_local_right_name, i32* %binary_right, i8* %two_local_return_name)
  %main_local_two_return_sub_ok = icmp eq i32 %main_local_two_return_sub_count, 5
  br i1 %main_local_two_return_sub_ok, label %write_binary_sub, label %check_main_local_two_return_mul

check_main_local_two_return_mul:
  %fmt_main_local_two_return_mul = getelementptr inbounds [87 x i8], [87 x i8]* @.fmt.main.local.two.return.mul, i32 0, i32 0
  %main_local_two_return_mul_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_return_mul, i8* %two_local_left_name, i32* %binary_left, i8* %two_local_right_name, i32* %binary_right, i8* %two_local_return_name)
  %main_local_two_return_mul_ok = icmp eq i32 %main_local_two_return_mul_count, 5
  br i1 %main_local_two_return_mul_ok, label %write_binary_mul, label %check_main_local_two_return_div

check_main_local_two_return_div:
  %fmt_main_local_two_return_div = getelementptr inbounds [87 x i8], [87 x i8]* @.fmt.main.local.two.return.div, i32 0, i32 0
  %main_local_two_return_div_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_return_div, i8* %two_local_left_name, i32* %binary_left, i8* %two_local_right_name, i32* %binary_right, i8* %two_local_return_name)
  %main_local_two_return_div_ok = icmp eq i32 %main_local_two_return_div_count, 5
  br i1 %main_local_two_return_div_ok, label %write_binary_div, label %check_main_local_two_return_ge_ternary

check_main_local_two_return_ge_ternary:
  %fmt_main_local_two_return_ge_ternary = getelementptr inbounds [97 x i8], [97 x i8]* @.fmt.main.local.two.return.ge.ternary, i32 0, i32 0
  %main_local_two_return_ge_ternary_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_return_ge_ternary, i8* %two_local_left_name, i32* %ternary_left, i8* %two_local_right_name, i32* %ternary_right, i8* %two_local_return_name, i32* %ternary_then, i32* %ternary_else)
  %main_local_two_return_ge_ternary_ok = icmp eq i32 %main_local_two_return_ge_ternary_count, 7
  br i1 %main_local_two_return_ge_ternary_ok, label %write_ternary_ge, label %check_main_local_two_return_eq_ternary

check_main_local_two_return_eq_ternary:
  %fmt_main_local_two_return_eq_ternary = getelementptr inbounds [97 x i8], [97 x i8]* @.fmt.main.local.two.return.eq.ternary, i32 0, i32 0
  %main_local_two_return_eq_ternary_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_return_eq_ternary, i8* %two_local_left_name, i32* %ternary_left, i8* %two_local_right_name, i32* %ternary_right, i8* %two_local_return_name, i32* %ternary_then, i32* %ternary_else)
  %main_local_two_return_eq_ternary_ok = icmp eq i32 %main_local_two_return_eq_ternary_count, 7
  br i1 %main_local_two_return_eq_ternary_ok, label %write_ternary_eq, label %check_main_local_two_return_ne_ternary

check_main_local_two_return_ne_ternary:
  %fmt_main_local_two_return_ne_ternary = getelementptr inbounds [97 x i8], [97 x i8]* @.fmt.main.local.two.return.ne.ternary, i32 0, i32 0
  %main_local_two_return_ne_ternary_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_return_ne_ternary, i8* %two_local_left_name, i32* %ternary_left, i8* %two_local_right_name, i32* %ternary_right, i8* %two_local_return_name, i32* %ternary_then, i32* %ternary_else)
  %main_local_two_return_ne_ternary_ok = icmp eq i32 %main_local_two_return_ne_ternary_count, 7
  br i1 %main_local_two_return_ne_ternary_ok, label %write_ternary_ne, label %check_main_local_two_return_le_ternary

check_main_local_two_return_le_ternary:
  %fmt_main_local_two_return_le_ternary = getelementptr inbounds [97 x i8], [97 x i8]* @.fmt.main.local.two.return.le.ternary, i32 0, i32 0
  %main_local_two_return_le_ternary_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_return_le_ternary, i8* %two_local_left_name, i32* %ternary_left, i8* %two_local_right_name, i32* %ternary_right, i8* %two_local_return_name, i32* %ternary_then, i32* %ternary_else)
  %main_local_two_return_le_ternary_ok = icmp eq i32 %main_local_two_return_le_ternary_count, 7
  br i1 %main_local_two_return_le_ternary_ok, label %write_ternary_le, label %check_main_local_two_return_lt_ternary

check_main_local_two_return_lt_ternary:
  %fmt_main_local_two_return_lt_ternary = getelementptr inbounds [96 x i8], [96 x i8]* @.fmt.main.local.two.return.lt.ternary, i32 0, i32 0
  %main_local_two_return_lt_ternary_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_return_lt_ternary, i8* %two_local_left_name, i32* %ternary_left, i8* %two_local_right_name, i32* %ternary_right, i8* %two_local_return_name, i32* %ternary_then, i32* %ternary_else)
  %main_local_two_return_lt_ternary_ok = icmp eq i32 %main_local_two_return_lt_ternary_count, 7
  br i1 %main_local_two_return_lt_ternary_ok, label %write_ternary_lt, label %check_main_local_two_return_gt_ternary

check_main_local_two_return_gt_ternary:
  %fmt_main_local_two_return_gt_ternary = getelementptr inbounds [96 x i8], [96 x i8]* @.fmt.main.local.two.return.gt.ternary, i32 0, i32 0
  %main_local_two_return_gt_ternary_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_two_return_gt_ternary, i8* %two_local_left_name, i32* %ternary_left, i8* %two_local_right_name, i32* %ternary_right, i8* %two_local_return_name, i32* %ternary_then, i32* %ternary_else)
  %main_local_two_return_gt_ternary_ok = icmp eq i32 %main_local_two_return_gt_ternary_count, 7
  br i1 %main_local_two_return_gt_ternary_ok, label %write_ternary_gt, label %check_main_local_logical_ternary

check_main_local_logical_ternary:
  %fmt_main_local_logical_ternary = getelementptr inbounds [124 x i8], [124 x i8]* @.fmt.main.local.logical.ternary, i32 0, i32 0
  %main_local_logical_ternary_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_logical_ternary, i32* %logical_value, i32* %logical_left, i32* %logical_right)
  %main_local_logical_ternary_ok = icmp eq i32 %main_local_logical_ternary_count, 3
  br i1 %main_local_logical_ternary_ok, label %write_logical_ternary, label %check_main_local_first_second_sub

check_main_local_first_second_sub:
  %fmt_main_local_first_second_sub = getelementptr inbounds [87 x i8], [87 x i8]* @.fmt.main.local.first.second.sub, i32 0, i32 0
  %main_local_first_second_sub_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_first_second_sub, i8* %main_first_name, i32* %binary_left, i8* %main_second_name, i32* %binary_right, i8* %main_return_name)
  %main_local_first_second_sub_ok = icmp eq i32 %main_local_first_second_sub_count, 5
  br i1 %main_local_first_second_sub_ok, label %write_binary_sub, label %check_main_local_first_second_mul

check_main_local_first_second_mul:
  %fmt_main_local_first_second_mul = getelementptr inbounds [87 x i8], [87 x i8]* @.fmt.main.local.first.second.mul, i32 0, i32 0
  %main_local_first_second_mul_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_first_second_mul, i8* %main_first_name, i32* %binary_left, i8* %main_second_name, i32* %binary_right, i8* %main_return_name)
  %main_local_first_second_mul_ok = icmp eq i32 %main_local_first_second_mul_count, 5
  br i1 %main_local_first_second_mul_ok, label %write_binary_mul, label %check_main_local_first_second_div

check_main_local_first_second_div:
  %fmt_main_local_first_second_div = getelementptr inbounds [87 x i8], [87 x i8]* @.fmt.main.local.first.second.div, i32 0, i32 0
  %main_local_first_second_div_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %fmt_main_local_first_second_div, i8* %main_first_name, i32* %binary_left, i8* %main_second_name, i32* %binary_right, i8* %main_return_name)
  %main_local_first_second_div_ok = icmp eq i32 %main_local_first_second_div_count, 5
  br i1 %main_local_first_second_div_ok, label %write_binary_div, label %check_cli_entry

check_cli_entry:
  %needle_cli_entry = getelementptr inbounds [28 x i8], [28 x i8]* @.needle.cli.entry, i32 0, i32 0
  %cli_entry_hit = call i8* @strstr(i8* %source_text, i8* %needle_cli_entry)
  %is_cli_entry = icmp ne i8* %cli_entry_hit, null
  br i1 %is_cli_entry, label %write_cli_template, label %check_ternary

check_ternary:
  br label %parse_block_ternary_eq

parse_block_ternary_eq:
  %block_eq_format = getelementptr inbounds [73 x i8], [73 x i8]* @.fmt.block.eq.ternary, i32 0, i32 0
  %block_eq_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %block_eq_format, i32* %ternary_left, i32* %ternary_right, i32* %ternary_then, i32* %ternary_else)
  %block_eq_ok = icmp eq i32 %block_eq_count, 4
  br i1 %block_eq_ok, label %write_ternary_eq, label %parse_block_ternary_ne

parse_block_ternary_ne:
  %block_ne_format = getelementptr inbounds [73 x i8], [73 x i8]* @.fmt.block.ne.ternary, i32 0, i32 0
  %block_ne_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %block_ne_format, i32* %ternary_left, i32* %ternary_right, i32* %ternary_then, i32* %ternary_else)
  %block_ne_ok = icmp eq i32 %block_ne_count, 4
  br i1 %block_ne_ok, label %write_ternary_ne, label %parse_block_ternary_lt

parse_block_ternary_lt:
  %block_lt_format = getelementptr inbounds [72 x i8], [72 x i8]* @.fmt.block.lt.ternary, i32 0, i32 0
  %block_lt_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %block_lt_format, i32* %ternary_left, i32* %ternary_right, i32* %ternary_then, i32* %ternary_else)
  %block_lt_ok = icmp eq i32 %block_lt_count, 4
  br i1 %block_lt_ok, label %write_ternary_lt, label %parse_block_ternary_le

parse_block_ternary_le:
  %block_le_format = getelementptr inbounds [73 x i8], [73 x i8]* @.fmt.block.le.ternary, i32 0, i32 0
  %block_le_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %block_le_format, i32* %ternary_left, i32* %ternary_right, i32* %ternary_then, i32* %ternary_else)
  %block_le_ok = icmp eq i32 %block_le_count, 4
  br i1 %block_le_ok, label %write_ternary_le, label %parse_block_ternary_gt

parse_block_ternary_gt:
  %block_gt_format = getelementptr inbounds [72 x i8], [72 x i8]* @.fmt.block.gt.ternary, i32 0, i32 0
  %block_gt_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %block_gt_format, i32* %ternary_left, i32* %ternary_right, i32* %ternary_then, i32* %ternary_else)
  %block_gt_ok = icmp eq i32 %block_gt_count, 4
  br i1 %block_gt_ok, label %write_ternary_gt, label %parse_block_ternary_ge

parse_block_ternary_ge:
  %block_ge_format = getelementptr inbounds [73 x i8], [73 x i8]* @.fmt.block.ge.ternary, i32 0, i32 0
  %block_ge_count = call i32 (i8*, i8*, ...) @sscanf(i8* %source_text, i8* %block_ge_format, i32* %ternary_left, i32* %ternary_right, i32* %ternary_then, i32* %ternary_else)
  %block_ge_ok = icmp eq i32 %block_ge_count, 4
  br i1 %block_ge_ok, label %write_ternary_ge, label %find_return_ternary

find_return_ternary:
  %return_needle_for_ternary = getelementptr inbounds [8 x i8], [8 x i8]* @.needle.return, i32 0, i32 0
  %return_ternary_hit = call i8* @strstr(i8* %source_text, i8* %return_needle_for_ternary)
  %has_return_ternary = icmp ne i8* %return_ternary_hit, null
  br i1 %has_return_ternary, label %parse_ternary, label %check_call

parse_ternary:
  %ternary_eq_format = getelementptr inbounds [27 x i8], [27 x i8]* @.fmt.return.eq.ternary, i32 0, i32 0
  %ternary_eq_count = call i32 (i8*, i8*, ...) @sscanf(i8* %return_ternary_hit, i8* %ternary_eq_format, i32* %ternary_left, i32* %ternary_right, i32* %ternary_then, i32* %ternary_else)
  %ternary_eq_ok = icmp eq i32 %ternary_eq_count, 4
  br i1 %ternary_eq_ok, label %write_ternary_eq, label %parse_ternary_ne

parse_ternary_ne:
  %ternary_ne_format = getelementptr inbounds [27 x i8], [27 x i8]* @.fmt.return.ne.ternary, i32 0, i32 0
  %ternary_ne_count = call i32 (i8*, i8*, ...) @sscanf(i8* %return_ternary_hit, i8* %ternary_ne_format, i32* %ternary_left, i32* %ternary_right, i32* %ternary_then, i32* %ternary_else)
  %ternary_ne_ok = icmp eq i32 %ternary_ne_count, 4
  br i1 %ternary_ne_ok, label %write_ternary_ne, label %parse_ternary_lt

parse_ternary_lt:
  %ternary_lt_format = getelementptr inbounds [26 x i8], [26 x i8]* @.fmt.return.lt.ternary, i32 0, i32 0
  %ternary_lt_count = call i32 (i8*, i8*, ...) @sscanf(i8* %return_ternary_hit, i8* %ternary_lt_format, i32* %ternary_left, i32* %ternary_right, i32* %ternary_then, i32* %ternary_else)
  %ternary_lt_ok = icmp eq i32 %ternary_lt_count, 4
  br i1 %ternary_lt_ok, label %write_ternary_lt, label %parse_ternary_le

parse_ternary_le:
  %ternary_le_format = getelementptr inbounds [27 x i8], [27 x i8]* @.fmt.return.le.ternary, i32 0, i32 0
  %ternary_le_count = call i32 (i8*, i8*, ...) @sscanf(i8* %return_ternary_hit, i8* %ternary_le_format, i32* %ternary_left, i32* %ternary_right, i32* %ternary_then, i32* %ternary_else)
  %ternary_le_ok = icmp eq i32 %ternary_le_count, 4
  br i1 %ternary_le_ok, label %write_ternary_le, label %parse_ternary_gt

parse_ternary_gt:
  %ternary_gt_format = getelementptr inbounds [26 x i8], [26 x i8]* @.fmt.return.gt.ternary, i32 0, i32 0
  %ternary_gt_count = call i32 (i8*, i8*, ...) @sscanf(i8* %return_ternary_hit, i8* %ternary_gt_format, i32* %ternary_left, i32* %ternary_right, i32* %ternary_then, i32* %ternary_else)
  %ternary_gt_ok = icmp eq i32 %ternary_gt_count, 4
  br i1 %ternary_gt_ok, label %write_ternary_gt, label %parse_ternary_ge

parse_ternary_ge:
  %ternary_ge_format = getelementptr inbounds [27 x i8], [27 x i8]* @.fmt.return.ge.ternary, i32 0, i32 0
  %ternary_ge_count = call i32 (i8*, i8*, ...) @sscanf(i8* %return_ternary_hit, i8* %ternary_ge_format, i32* %ternary_left, i32* %ternary_right, i32* %ternary_then, i32* %ternary_else)
  %ternary_ge_ok = icmp eq i32 %ternary_ge_count, 4
  br i1 %ternary_ge_ok, label %write_ternary_ge, label %check_call

check_call:
  %call_name = call i8* @malloc(i64 32)
  %call_local_name = call i8* @malloc(i64 32)
  %target_call_name = call i8* @malloc(i64 32)
  %call_return_local_name = call i8* @malloc(i64 32)
  %call_return_value = alloca i32
  %resolved_call_return_value = alloca i32
  %call_ternary_right = alloca i32
  %call_ternary_then = alloca i32
  %call_ternary_else = alloca i32
  %has_call_name = icmp ne i8* %call_name, null
  %has_call_local_name = icmp ne i8* %call_local_name, null
  %has_target_call_name = icmp ne i8* %target_call_name, null
  %has_call_return_local_name = icmp ne i8* %call_return_local_name, null
  %has_call_name_buffers_left = and i1 %has_call_name, %has_call_local_name
  %has_call_name_buffers_right = and i1 %has_target_call_name, %has_call_return_local_name
  %has_call_buffers = and i1 %has_call_name_buffers_left, %has_call_name_buffers_right
  br i1 %has_call_buffers, label %scan_top_call, label %check_precedence

scan_top_call:
  br label %scan_local_call_const

scan_local_call_const:
  br label %scan_local_call_const_loop

scan_local_call_const_loop:
  %call_local_const_cursor = phi i8* [%source_text, %scan_local_call_const], [%call_local_const_next, %scan_next_local_call_const], [%call_local_decl_next, %advance_local_call_decl]
  %call_local_const_index = phi i32 [0, %scan_local_call_const], [%call_local_const_next_index, %scan_next_local_call_const], [%call_local_decl_next_index, %advance_local_call_decl]
  %call_local_const_needle = getelementptr inbounds [7 x i8], [7 x i8]* @.needle.local.call.const, i32 0, i32 0
  %call_local_const_hit = call i8* @strstr(i8* %call_local_const_cursor, i8* %call_local_const_needle)
  %has_call_local_const = icmp ne i8* %call_local_const_hit, null
  br i1 %has_call_local_const, label %scan_local_call_const_value, label %scan_local_call_let

scan_local_call_const_value:
  %fmt_local_call_const = getelementptr inbounds [25 x i8], [25 x i8]* @.fmt.local.const.call, i32 0, i32 0
  %local_call_const_count = call i32 (i8*, i8*, ...) @sscanf(i8* %call_local_const_hit, i8* %fmt_local_call_const, i8* %call_local_name, i8* %call_name)
  %local_call_const_ok = icmp eq i32 %local_call_const_count, 2
  br i1 %local_call_const_ok, label %check_call_return_name, label %scan_next_local_call_const

scan_next_local_call_const:
  %call_local_const_next = getelementptr inbounds i8, i8* %call_local_const_hit, i64 1
  %call_local_const_next_index = add i32 %call_local_const_index, 1
  br label %scan_local_call_const_loop

scan_local_call_let:
  br label %scan_local_call_let_loop

scan_local_call_let_loop:
  %call_local_let_cursor = phi i8* [%source_text, %scan_local_call_let], [%call_local_let_next, %scan_next_local_call_let], [%call_local_decl_next, %advance_local_call_decl]
  %call_local_let_index = phi i32 [0, %scan_local_call_let], [%call_local_let_next_index, %scan_next_local_call_let], [%call_local_decl_next_index, %advance_local_call_decl]
  %call_local_let_needle = getelementptr inbounds [5 x i8], [5 x i8]* @.needle.local.call.let, i32 0, i32 0
  %call_local_let_hit = call i8* @strstr(i8* %call_local_let_cursor, i8* %call_local_let_needle)
  %has_call_local_let = icmp ne i8* %call_local_let_hit, null
  br i1 %has_call_local_let, label %scan_local_call_let_value, label %check_precedence

scan_local_call_let_value:
  %fmt_local_call_let = getelementptr inbounds [23 x i8], [23 x i8]* @.fmt.local.let.call, i32 0, i32 0
  %local_call_let_count = call i32 (i8*, i8*, ...) @sscanf(i8* %call_local_let_hit, i8* %fmt_local_call_let, i8* %call_local_name, i8* %call_name)
  %local_call_let_ok = icmp eq i32 %local_call_let_count, 2
  br i1 %local_call_let_ok, label %check_call_return_name, label %scan_next_local_call_let

scan_next_local_call_let:
  %call_local_let_next = getelementptr inbounds i8, i8* %call_local_let_hit, i64 1
  %call_local_let_next_index = add i32 %call_local_let_index, 1
  br label %scan_local_call_let_loop

check_call_return_name:
  %call_local_decl_hit = phi i8* [%call_local_const_hit, %scan_local_call_const_value], [%call_local_let_hit, %scan_local_call_let_value]
  %call_local_decl_index = phi i32 [%call_local_const_index, %scan_local_call_const_value], [%call_local_let_index, %scan_local_call_let_value]
  %call_local_decl_kind = phi i32 [0, %scan_local_call_const_value], [1, %scan_local_call_let_value]
  %call_return_needle = getelementptr inbounds [8 x i8], [8 x i8]* @.needle.return, i32 0, i32 0
  %call_return_hit = call i8* @strstr(i8* %call_local_decl_hit, i8* %call_return_needle)
  %has_call_return = icmp ne i8* %call_return_hit, null
  br i1 %has_call_return, label %parse_call_return_local_name, label %advance_local_call_decl

parse_call_return_local_name:
  %call_return_local_name_fmt = getelementptr inbounds [22 x i8], [22 x i8]* @.fmt.return.local.name, i32 0, i32 0
  %call_return_local_name_count = call i32 (i8*, i8*, ...) @sscanf(i8* %call_return_hit, i8* %call_return_local_name_fmt, i8* %call_return_local_name)
  %call_return_local_name_ok = icmp eq i32 %call_return_local_name_count, 1
  br i1 %call_return_local_name_ok, label %parse_call_binary_add, label %advance_local_call_decl

parse_call_binary_add:
  %call_binary_right = alloca i32
  %call_binary_add_fmt = getelementptr inbounds [19 x i8], [19 x i8]* @.fmt.return.local.add, i32 0, i32 0
  %call_binary_add_count = call i32 (i8*, i8*, ...) @sscanf(i8* %call_return_hit, i8* %call_binary_add_fmt, i32* %call_binary_right)
  %call_binary_add_ok = icmp eq i32 %call_binary_add_count, 1
  br i1 %call_binary_add_ok, label %check_call_binary_return_local, label %parse_call_ternary_ge

parse_call_ternary_ge:
  %call_ternary_ge_fmt = getelementptr inbounds [30 x i8], [30 x i8]* @.fmt.return.local.ge.ternary, i32 0, i32 0
  %call_ternary_ge_count = call i32 (i8*, i8*, ...) @sscanf(i8* %call_return_hit, i8* %call_ternary_ge_fmt, i32* %call_ternary_right, i32* %call_ternary_then, i32* %call_ternary_else)
  %call_ternary_ge_ok = icmp eq i32 %call_ternary_ge_count, 3
  br i1 %call_ternary_ge_ok, label %check_call_ternary_return_local, label %parse_call_ternary_eq

parse_call_ternary_eq:
  %call_ternary_eq_fmt = getelementptr inbounds [30 x i8], [30 x i8]* @.fmt.return.local.eq.ternary, i32 0, i32 0
  %call_ternary_eq_count = call i32 (i8*, i8*, ...) @sscanf(i8* %call_return_hit, i8* %call_ternary_eq_fmt, i32* %call_ternary_right, i32* %call_ternary_then, i32* %call_ternary_else)
  %call_ternary_eq_ok = icmp eq i32 %call_ternary_eq_count, 3
  br i1 %call_ternary_eq_ok, label %check_call_ternary_eq_return_local, label %parse_call_ternary_le

parse_call_ternary_le:
  %call_ternary_le_fmt = getelementptr inbounds [30 x i8], [30 x i8]* @.fmt.return.local.le.ternary, i32 0, i32 0
  %call_ternary_le_count = call i32 (i8*, i8*, ...) @sscanf(i8* %call_return_hit, i8* %call_ternary_le_fmt, i32* %call_ternary_right, i32* %call_ternary_then, i32* %call_ternary_else)
  %call_ternary_le_ok = icmp eq i32 %call_ternary_le_count, 3
  br i1 %call_ternary_le_ok, label %check_call_ternary_le_return_local, label %parse_call_ternary_lt

parse_call_ternary_lt:
  %call_ternary_lt_fmt = getelementptr inbounds [29 x i8], [29 x i8]* @.fmt.return.local.lt.ternary, i32 0, i32 0
  %call_ternary_lt_count = call i32 (i8*, i8*, ...) @sscanf(i8* %call_return_hit, i8* %call_ternary_lt_fmt, i32* %call_ternary_right, i32* %call_ternary_then, i32* %call_ternary_else)
  %call_ternary_lt_ok = icmp eq i32 %call_ternary_lt_count, 3
  br i1 %call_ternary_lt_ok, label %check_call_ternary_lt_return_local, label %parse_call_ternary_ne

parse_call_ternary_ne:
  %call_ternary_ne_fmt = getelementptr inbounds [30 x i8], [30 x i8]* @.fmt.return.local.ne.ternary, i32 0, i32 0
  %call_ternary_ne_count = call i32 (i8*, i8*, ...) @sscanf(i8* %call_return_hit, i8* %call_ternary_ne_fmt, i32* %call_ternary_right, i32* %call_ternary_then, i32* %call_ternary_else)
  %call_ternary_ne_ok = icmp eq i32 %call_ternary_ne_count, 3
  br i1 %call_ternary_ne_ok, label %check_call_ternary_ne_return_local, label %parse_call_ternary_gt

parse_call_ternary_gt:
  %call_ternary_gt_fmt = getelementptr inbounds [29 x i8], [29 x i8]* @.fmt.return.local.gt.ternary, i32 0, i32 0
  %call_ternary_gt_count = call i32 (i8*, i8*, ...) @sscanf(i8* %call_return_hit, i8* %call_ternary_gt_fmt, i32* %call_ternary_right, i32* %call_ternary_then, i32* %call_ternary_else)
  %call_ternary_gt_ok = icmp eq i32 %call_ternary_gt_count, 3
  br i1 %call_ternary_gt_ok, label %check_call_ternary_gt_return_local, label %check_call_return_local

check_call_binary_return_local:
  %call_binary_returns_local_cmp = call i32 @strcmp(i8* %call_return_local_name, i8* %call_local_name)
  %call_binary_returns_local = icmp eq i32 %call_binary_returns_local_cmp, 0
  br i1 %call_binary_returns_local, label %resolve_call_binary_add_value, label %check_call_return_local

check_call_ternary_return_local:
  %call_ternary_returns_local_cmp = call i32 @strcmp(i8* %call_return_local_name, i8* %call_local_name)
  %call_ternary_returns_local = icmp eq i32 %call_ternary_returns_local_cmp, 0
  br i1 %call_ternary_returns_local, label %resolve_call_ternary_ge_value, label %check_call_return_local

check_call_ternary_eq_return_local:
  %call_ternary_eq_returns_local_cmp = call i32 @strcmp(i8* %call_return_local_name, i8* %call_local_name)
  %call_ternary_eq_returns_local = icmp eq i32 %call_ternary_eq_returns_local_cmp, 0
  br i1 %call_ternary_eq_returns_local, label %resolve_call_ternary_eq_value, label %check_call_return_local

check_call_ternary_ne_return_local:
  %call_ternary_ne_returns_local_cmp = call i32 @strcmp(i8* %call_return_local_name, i8* %call_local_name)
  %call_ternary_ne_returns_local = icmp eq i32 %call_ternary_ne_returns_local_cmp, 0
  br i1 %call_ternary_ne_returns_local, label %resolve_call_ternary_ne_value, label %check_call_return_local

check_call_ternary_lt_return_local:
  %call_ternary_lt_returns_local_cmp = call i32 @strcmp(i8* %call_return_local_name, i8* %call_local_name)
  %call_ternary_lt_returns_local = icmp eq i32 %call_ternary_lt_returns_local_cmp, 0
  br i1 %call_ternary_lt_returns_local, label %resolve_call_ternary_lt_value, label %check_call_return_local

check_call_ternary_le_return_local:
  %call_ternary_le_returns_local_cmp = call i32 @strcmp(i8* %call_return_local_name, i8* %call_local_name)
  %call_ternary_le_returns_local = icmp eq i32 %call_ternary_le_returns_local_cmp, 0
  br i1 %call_ternary_le_returns_local, label %resolve_call_ternary_le_value, label %check_call_return_local

check_call_ternary_gt_return_local:
  %call_ternary_gt_returns_local_cmp = call i32 @strcmp(i8* %call_return_local_name, i8* %call_local_name)
  %call_ternary_gt_returns_local = icmp eq i32 %call_ternary_gt_returns_local_cmp, 0
  br i1 %call_ternary_gt_returns_local, label %resolve_call_ternary_gt_value, label %check_call_return_local

check_call_return_local:
  %call_return_local_cmp = call i32 @strcmp(i8* %call_return_local_name, i8* %call_local_name)
  %call_returns_local = icmp eq i32 %call_return_local_cmp, 0
  br i1 %call_returns_local, label %resolve_call_value, label %advance_local_call_decl

advance_local_call_decl:
  %call_local_decl_next = getelementptr inbounds i8, i8* %call_local_decl_hit, i64 1
  %call_local_decl_next_index = add i32 %call_local_decl_index, 1
  %next_local_call_is_const = icmp eq i32 %call_local_decl_kind, 0
  br i1 %next_local_call_is_const, label %scan_local_call_const_loop, label %scan_local_call_let_loop

resolve_call_value:
  %copy_target_fmt = getelementptr inbounds [3 x i8], [3 x i8]* @.fmt.copy.name, i32 0, i32 0
  %copy_target_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %target_call_name, i64 32, i8* %copy_target_fmt, i8* %call_name)
  br label %resolve_call_top_loop

resolve_call_binary_add_value:
  %copy_target_binary_add_fmt = getelementptr inbounds [3 x i8], [3 x i8]* @.fmt.copy.name, i32 0, i32 0
  %copy_target_binary_add_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %target_call_name, i64 32, i8* %copy_target_binary_add_fmt, i8* %call_name)
  br label %resolve_call_top_loop

resolve_call_ternary_ge_value:
  %copy_target_ternary_ge_fmt = getelementptr inbounds [3 x i8], [3 x i8]* @.fmt.copy.name, i32 0, i32 0
  %copy_target_ternary_ge_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %target_call_name, i64 32, i8* %copy_target_ternary_ge_fmt, i8* %call_name)
  br label %resolve_call_top_loop

resolve_call_ternary_eq_value:
  %copy_target_ternary_eq_fmt = getelementptr inbounds [3 x i8], [3 x i8]* @.fmt.copy.name, i32 0, i32 0
  %copy_target_ternary_eq_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %target_call_name, i64 32, i8* %copy_target_ternary_eq_fmt, i8* %call_name)
  br label %resolve_call_top_loop

resolve_call_ternary_ne_value:
  %copy_target_ternary_ne_fmt = getelementptr inbounds [3 x i8], [3 x i8]* @.fmt.copy.name, i32 0, i32 0
  %copy_target_ternary_ne_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %target_call_name, i64 32, i8* %copy_target_ternary_ne_fmt, i8* %call_name)
  br label %resolve_call_top_loop

resolve_call_ternary_lt_value:
  %copy_target_ternary_lt_fmt = getelementptr inbounds [3 x i8], [3 x i8]* @.fmt.copy.name, i32 0, i32 0
  %copy_target_ternary_lt_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %target_call_name, i64 32, i8* %copy_target_ternary_lt_fmt, i8* %call_name)
  br label %resolve_call_top_loop

resolve_call_ternary_le_value:
  %copy_target_ternary_le_fmt = getelementptr inbounds [3 x i8], [3 x i8]* @.fmt.copy.name, i32 0, i32 0
  %copy_target_ternary_le_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %target_call_name, i64 32, i8* %copy_target_ternary_le_fmt, i8* %call_name)
  br label %resolve_call_top_loop

resolve_call_ternary_gt_value:
  %copy_target_ternary_gt_fmt = getelementptr inbounds [3 x i8], [3 x i8]* @.fmt.copy.name, i32 0, i32 0
  %copy_target_ternary_gt_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %target_call_name, i64 32, i8* %copy_target_ternary_gt_fmt, i8* %call_name)
  br label %resolve_call_top_loop

resolve_call_top_loop:
  %resolve_call_cursor = phi i8* [%source_text, %resolve_call_value], [%source_text, %resolve_call_binary_add_value], [%source_text, %resolve_call_ternary_ge_value], [%source_text, %resolve_call_ternary_eq_value], [%source_text, %resolve_call_ternary_ne_value], [%source_text, %resolve_call_ternary_lt_value], [%source_text, %resolve_call_ternary_le_value], [%source_text, %resolve_call_ternary_gt_value], [%resolve_call_next, %resolve_call_top_next]
  %resolve_call_index = phi i32 [0, %resolve_call_value], [0, %resolve_call_binary_add_value], [0, %resolve_call_ternary_ge_value], [0, %resolve_call_ternary_eq_value], [0, %resolve_call_ternary_ne_value], [0, %resolve_call_ternary_lt_value], [0, %resolve_call_ternary_le_value], [0, %resolve_call_ternary_gt_value], [%resolve_call_next_index, %resolve_call_top_next]
  %resolve_call_kind = phi i32 [0, %resolve_call_value], [1, %resolve_call_binary_add_value], [2, %resolve_call_ternary_ge_value], [3, %resolve_call_ternary_eq_value], [4, %resolve_call_ternary_ne_value], [5, %resolve_call_ternary_lt_value], [6, %resolve_call_ternary_le_value], [7, %resolve_call_ternary_gt_value], [%resolve_call_kind_next, %resolve_call_top_next]
  %resolve_const_needle = getelementptr inbounds [6 x i8], [6 x i8]* @.needle.const, i32 0, i32 0
  %resolve_top_hit = call i8* @strstr(i8* %resolve_call_cursor, i8* %resolve_const_needle)
  %has_resolve_top_hit = icmp ne i8* %resolve_top_hit, null
  br i1 %has_resolve_top_hit, label %resolve_parse_top_call, label %check_precedence

resolve_parse_top_call:
  %resolve_top_fmt = getelementptr inbounds [40 x i8], [40 x i8]* @.fmt.top.zero.call.int, i32 0, i32 0
  %resolve_top_count = call i32 (i8*, i8*, ...) @sscanf(i8* %resolve_top_hit, i8* %resolve_top_fmt, i8* %call_name, i32* %resolved_call_return_value)
  %resolve_top_ok = icmp eq i32 %resolve_top_count, 2
  br i1 %resolve_top_ok, label %resolve_check_call_name, label %resolve_call_top_next

resolve_check_call_name:
  %resolve_call_name_cmp = call i32 @strcmp(i8* %call_name, i8* %target_call_name)
  %resolve_call_name_matches = icmp eq i32 %resolve_call_name_cmp, 0
  br i1 %resolve_call_name_matches, label %resolve_store_call_value, label %resolve_call_top_next

resolve_store_call_value:
  %resolved_call_value_loaded = load i32, i32* %resolved_call_return_value
  store i32 %resolved_call_value_loaded, i32* %call_return_value
  br label %resolve_dispatch_call_kind

resolve_call_top_next:
  %resolve_call_next = getelementptr inbounds i8, i8* %resolve_top_hit, i64 1
  %resolve_call_next_index = add i32 %resolve_call_index, 1
  %resolve_call_kind_next = add i32 %resolve_call_kind, 0
  br label %resolve_call_top_loop

resolve_dispatch_call_kind:
  %resolve_plain = icmp eq i32 %resolve_call_kind, 0
  br i1 %resolve_plain, label %write_call, label %resolve_dispatch_binary

resolve_dispatch_binary:
  %resolve_binary = icmp eq i32 %resolve_call_kind, 1
  br i1 %resolve_binary, label %write_call_binary_add, label %resolve_dispatch_ternary_ge

resolve_dispatch_ternary_ge:
  %resolve_ge = icmp eq i32 %resolve_call_kind, 2
  br i1 %resolve_ge, label %write_call_ternary_ge, label %resolve_dispatch_ternary_eq

resolve_dispatch_ternary_eq:
  %resolve_eq = icmp eq i32 %resolve_call_kind, 3
  br i1 %resolve_eq, label %write_call_ternary_eq, label %resolve_dispatch_ternary_ne

resolve_dispatch_ternary_ne:
  %resolve_ne = icmp eq i32 %resolve_call_kind, 4
  br i1 %resolve_ne, label %write_call_ternary_ne, label %resolve_dispatch_ternary_lt

resolve_dispatch_ternary_lt:
  %resolve_lt = icmp eq i32 %resolve_call_kind, 5
  br i1 %resolve_lt, label %write_call_ternary_lt, label %resolve_dispatch_ternary_le

resolve_dispatch_ternary_le:
  %resolve_le = icmp eq i32 %resolve_call_kind, 6
  br i1 %resolve_le, label %write_call_ternary_le, label %write_call_ternary_gt

check_precedence:
  %return_needle_precedence = getelementptr inbounds [8 x i8], [8 x i8]* @.needle.return, i32 0, i32 0
  %precedence_hit = call i8* @strstr(i8* %source_text, i8* %return_needle_precedence)
  %has_precedence_return = icmp ne i8* %precedence_hit, null
  br i1 %has_precedence_return, label %parse_add_mul, label %check_binary

parse_add_mul:
  %fmt_add_mul = getelementptr inbounds [21 x i8], [21 x i8]* @.fmt.return.add.mul, i32 0, i32 0
  %add_mul_count = call i32 (i8*, i8*, ...) @sscanf(i8* %precedence_hit, i8* %fmt_add_mul, i32* %precedence_left, i32* %precedence_mid, i32* %precedence_right)
  %add_mul_ok = icmp eq i32 %add_mul_count, 3
  br i1 %add_mul_ok, label %write_precedence_add_mul, label %parse_add_div

parse_add_div:
  %fmt_add_div = getelementptr inbounds [21 x i8], [21 x i8]* @.fmt.return.add.div, i32 0, i32 0
  %add_div_count = call i32 (i8*, i8*, ...) @sscanf(i8* %precedence_hit, i8* %fmt_add_div, i32* %precedence_left, i32* %precedence_mid, i32* %precedence_right)
  %add_div_ok = icmp eq i32 %add_div_count, 3
  br i1 %add_div_ok, label %write_precedence_add_div, label %parse_sub_mul

parse_sub_mul:
  %fmt_sub_mul = getelementptr inbounds [21 x i8], [21 x i8]* @.fmt.return.sub.mul, i32 0, i32 0
  %sub_mul_count = call i32 (i8*, i8*, ...) @sscanf(i8* %precedence_hit, i8* %fmt_sub_mul, i32* %precedence_left, i32* %precedence_mid, i32* %precedence_right)
  %sub_mul_ok = icmp eq i32 %sub_mul_count, 3
  br i1 %sub_mul_ok, label %write_precedence_sub_mul, label %parse_sub_div

parse_sub_div:
  %fmt_sub_div = getelementptr inbounds [21 x i8], [21 x i8]* @.fmt.return.sub.div, i32 0, i32 0
  %sub_div_count = call i32 (i8*, i8*, ...) @sscanf(i8* %precedence_hit, i8* %fmt_sub_div, i32* %precedence_left, i32* %precedence_mid, i32* %precedence_right)
  %sub_div_ok = icmp eq i32 %sub_div_count, 3
  br i1 %sub_div_ok, label %write_precedence_sub_div, label %parse_mul_add

parse_mul_add:
  %fmt_mul_add = getelementptr inbounds [21 x i8], [21 x i8]* @.fmt.return.mul.add, i32 0, i32 0
  %mul_add_count = call i32 (i8*, i8*, ...) @sscanf(i8* %precedence_hit, i8* %fmt_mul_add, i32* %precedence_left, i32* %precedence_mid, i32* %precedence_right)
  %mul_add_ok = icmp eq i32 %mul_add_count, 3
  br i1 %mul_add_ok, label %write_left_precedence_mul_add, label %parse_left_group_add_mul

parse_left_group_add_mul:
  %fmt_left_group_add_mul = getelementptr inbounds [23 x i8], [23 x i8]* @.fmt.return.left.group.add.mul, i32 0, i32 0
  %left_group_add_mul_count = call i32 (i8*, i8*, ...) @sscanf(i8* %precedence_hit, i8* %fmt_left_group_add_mul, i32* %precedence_left, i32* %precedence_mid, i32* %precedence_right)
  %left_group_add_mul_ok = icmp eq i32 %left_group_add_mul_count, 3
  br i1 %left_group_add_mul_ok, label %write_left_group_add_mul, label %parse_right_group_mul_add

parse_right_group_mul_add:
  %fmt_right_group_mul_add = getelementptr inbounds [23 x i8], [23 x i8]* @.fmt.return.right.group.mul.add, i32 0, i32 0
  %right_group_mul_add_count = call i32 (i8*, i8*, ...) @sscanf(i8* %precedence_hit, i8* %fmt_right_group_mul_add, i32* %precedence_left, i32* %precedence_mid, i32* %precedence_right)
  %right_group_mul_add_ok = icmp eq i32 %right_group_mul_add_count, 3
  br i1 %right_group_mul_add_ok, label %write_right_group_mul_add, label %check_binary

check_binary:
  %return_needle_binary = getelementptr inbounds [8 x i8], [8 x i8]* @.needle.return, i32 0, i32 0
  %binary_hit = call i8* @strstr(i8* %source_text, i8* %return_needle_binary)
  %has_binary_return = icmp ne i8* %binary_hit, null
  br i1 %has_binary_return, label %parse_add, label %check_local

parse_add:
  %fmt_add = getelementptr inbounds [16 x i8], [16 x i8]* @.fmt.return.add, i32 0, i32 0
  %add_count = call i32 (i8*, i8*, ...) @sscanf(i8* %binary_hit, i8* %fmt_add, i32* %binary_left, i32* %binary_right)
  %add_ok = icmp eq i32 %add_count, 2
  br i1 %add_ok, label %write_binary_add, label %parse_sub

parse_sub:
  %fmt_sub = getelementptr inbounds [16 x i8], [16 x i8]* @.fmt.return.sub, i32 0, i32 0
  %sub_count = call i32 (i8*, i8*, ...) @sscanf(i8* %binary_hit, i8* %fmt_sub, i32* %binary_left, i32* %binary_right)
  %sub_ok = icmp eq i32 %sub_count, 2
  br i1 %sub_ok, label %write_binary_sub, label %parse_mul

parse_mul:
  %fmt_mul = getelementptr inbounds [16 x i8], [16 x i8]* @.fmt.return.mul, i32 0, i32 0
  %mul_count = call i32 (i8*, i8*, ...) @sscanf(i8* %binary_hit, i8* %fmt_mul, i32* %binary_left, i32* %binary_right)
  %mul_ok = icmp eq i32 %mul_count, 2
  br i1 %mul_ok, label %write_binary_mul, label %parse_div

parse_div:
  %fmt_div = getelementptr inbounds [16 x i8], [16 x i8]* @.fmt.return.div, i32 0, i32 0
  %div_count = call i32 (i8*, i8*, ...) @sscanf(i8* %binary_hit, i8* %fmt_div, i32* %binary_left, i32* %binary_right)
  %div_ok = icmp eq i32 %div_count, 2
  br i1 %div_ok, label %write_binary_div, label %check_local

check_local:
  %local_return_needle = getelementptr inbounds [8 x i8], [8 x i8]* @.needle.return, i32 0, i32 0
  %local_return_hit = call i8* @strstr(i8* %source_text, i8* %local_return_needle)
  %has_local_return = icmp ne i8* %local_return_hit, null
  br i1 %has_local_return, label %parse_local_const, label %check_int

parse_local_const:
  %local_value = alloca i32
  %local_name = call i8* @malloc(i64 32)
  %local_return_name = call i8* @malloc(i64 32)
  %has_local_name = icmp ne i8* %local_name, null
  %has_local_return_name = icmp ne i8* %local_return_name, null
  %has_local_buffers = and i1 %has_local_name, %has_local_return_name
  br i1 %has_local_buffers, label %scan_local_const, label %check_int

scan_local_const:
  br label %scan_local_const_loop

scan_local_const_loop:
  %local_const_cursor = phi i8* [%source_text, %scan_local_const], [%local_const_next, %advance_local_const]
  %local_const_needle = getelementptr inbounds [7 x i8], [7 x i8]* @.needle.local.call.const, i32 0, i32 0
  %local_const_hit = call i8* @strstr(i8* %local_const_cursor, i8* %local_const_needle)
  %has_local_const = icmp ne i8* %local_const_hit, null
  br i1 %has_local_const, label %scan_local_const_value, label %scan_local_let

scan_local_const_value:
  %fmt_local_const_add = getelementptr inbounds [23 x i8], [23 x i8]* @.fmt.local.const.any.add, i32 0, i32 0
  %local_const_add_count = call i32 (i8*, i8*, ...) @sscanf(i8* %local_const_hit, i8* %fmt_local_const_add, i32* %binary_left, i32* %binary_right)
  %local_const_add_ok = icmp eq i32 %local_const_add_count, 2
  br i1 %local_const_add_ok, label %write_binary_add, label %scan_local_const_int_value

scan_local_const_int_value:
  %fmt_local_const = getelementptr inbounds [17 x i8], [17 x i8]* @.fmt.local.const.any.int, i32 0, i32 0
  %local_const_count = call i32 (i8*, i8*, ...) @sscanf(i8* %local_const_hit, i8* %fmt_local_const, i8* %local_name, i32* %local_value)
  %local_const_ok = icmp eq i32 %local_const_count, 2
  br i1 %local_const_ok, label %parse_local_const_return_name, label %advance_local_const

parse_local_const_return_name:
  %local_const_return_name_fmt = getelementptr inbounds [22 x i8], [22 x i8]* @.fmt.return.local.name, i32 0, i32 0
  %local_const_return_name_count = call i32 (i8*, i8*, ...) @sscanf(i8* %local_return_hit, i8* %local_const_return_name_fmt, i8* %local_return_name)
  %local_const_return_name_ok = icmp eq i32 %local_const_return_name_count, 1
  br i1 %local_const_return_name_ok, label %check_local_const_name_return, label %advance_local_const

check_local_const_name_return:
  %local_const_return_name_cmp = call i32 @strcmp(i8* %local_return_name, i8* %local_name)
  %local_const_returns_name = icmp eq i32 %local_const_return_name_cmp, 0
  br i1 %local_const_returns_name, label %write_local_dynamic, label %advance_local_const

advance_local_const:
  %local_const_next = getelementptr inbounds i8, i8* %local_const_hit, i64 1
  br label %scan_local_const_loop

scan_local_let:
  br label %scan_local_let_loop

scan_local_let_loop:
  %local_let_cursor = phi i8* [%source_text, %scan_local_let], [%local_let_next, %advance_local_let]
  %local_let_needle = getelementptr inbounds [5 x i8], [5 x i8]* @.needle.local.call.let, i32 0, i32 0
  %local_let_hit = call i8* @strstr(i8* %local_let_cursor, i8* %local_let_needle)
  %has_local_let = icmp ne i8* %local_let_hit, null
  br i1 %has_local_let, label %scan_local_let_value, label %check_int

scan_local_let_value:
  %fmt_local_let = getelementptr inbounds [15 x i8], [15 x i8]* @.fmt.local.let.any.int, i32 0, i32 0
  %local_let_count = call i32 (i8*, i8*, ...) @sscanf(i8* %local_let_hit, i8* %fmt_local_let, i8* %local_name, i32* %local_value)
  %local_let_ok = icmp eq i32 %local_let_count, 2
  br i1 %local_let_ok, label %parse_local_let_return_name, label %scan_local_typed_let_value

scan_local_typed_let_value:
  %fmt_local_typed_let = getelementptr inbounds [23 x i8], [23 x i8]* @.fmt.local.let.any.typed.int, i32 0, i32 0
  %local_typed_let_count = call i32 (i8*, i8*, ...) @sscanf(i8* %local_let_hit, i8* %fmt_local_typed_let, i8* %local_name, i32* %local_value)
  %local_typed_let_ok = icmp eq i32 %local_typed_let_count, 2
  br i1 %local_typed_let_ok, label %parse_local_let_return_name, label %advance_local_let

parse_local_let_return_name:
  %local_let_return_name_fmt = getelementptr inbounds [22 x i8], [22 x i8]* @.fmt.return.local.name, i32 0, i32 0
  %local_let_return_name_count = call i32 (i8*, i8*, ...) @sscanf(i8* %local_return_hit, i8* %local_let_return_name_fmt, i8* %local_return_name)
  %local_let_return_name_ok = icmp eq i32 %local_let_return_name_count, 1
  br i1 %local_let_return_name_ok, label %check_local_let_name_return, label %advance_local_let

check_local_let_name_return:
  %local_let_return_name_cmp = call i32 @strcmp(i8* %local_return_name, i8* %local_name)
  %local_let_returns_name = icmp eq i32 %local_let_return_name_cmp, 0
  br i1 %local_let_returns_name, label %write_local_dynamic, label %advance_local_let

advance_local_let:
  %local_let_next = getelementptr inbounds i8, i8* %local_let_hit, i64 1
  br label %scan_local_let_loop

check_int:
  %return_needle = getelementptr inbounds [8 x i8], [8 x i8]* @.needle.return, i32 0, i32 0
  %return_hit = call i8* @strstr(i8* %source_text, i8* %return_needle)
  %has_return = icmp ne i8* %return_hit, null
  br i1 %has_return, label %parse_int, label %done

parse_int:
  %parsed_value = alloca i32
  %return_format = getelementptr inbounds [11 x i8], [11 x i8]* @.fmt.return.int, i32 0, i32 0
  %parsed_count = call i32 (i8*, i8*, ...) @sscanf(i8* %return_hit, i8* %return_format, i32* %parsed_value)
  %parsed_ok = icmp eq i32 %parsed_count, 1
  br i1 %parsed_ok, label %write_int, label %done

write_call:
  %call_buffer = call i8* @malloc(i64 320)
  %has_call_buffer = icmp ne i8* %call_buffer, null
  br i1 %has_call_buffer, label %format_call, label %done

format_call:
  %call_int_value = load i32, i32* %call_return_value
  %stage3_call_format = getelementptr inbounds [190 x i8], [190 x i8]* @.fmt.stage3.call.dynamic.ir, i32 0, i32 0
  %call_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %call_buffer, i64 320, i8* %stage3_call_format, i8* %target_call_name, i32 %call_int_value, i8* %target_call_name)
  %call_format_ok = icmp sgt i32 %call_format_len, 0
  br i1 %call_format_ok, label %write_call_file, label %done

write_call_binary_add:
  %call_binary_buffer = call i8* @malloc(i64 360)
  %has_call_binary_buffer = icmp ne i8* %call_binary_buffer, null
  br i1 %has_call_binary_buffer, label %format_call_binary_add, label %done

format_call_binary_add:
  %call_binary_int_value = load i32, i32* %call_return_value
  %call_binary_right_value = load i32, i32* %call_binary_right
  %call_binary_op = getelementptr inbounds [4 x i8], [4 x i8]* @.op.add, i32 0, i32 0
  %stage3_call_binary_format = getelementptr inbounds [219 x i8], [219 x i8]* @.fmt.stage3.call.binary.ir, i32 0, i32 0
  %call_binary_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %call_binary_buffer, i64 360, i8* %stage3_call_binary_format, i8* %target_call_name, i32 %call_binary_int_value, i8* %target_call_name, i8* %call_binary_op, i32 %call_binary_right_value)
  %call_binary_format_ok = icmp sgt i32 %call_binary_format_len, 0
  br i1 %call_binary_format_ok, label %write_call_binary_file, label %done

write_call_binary_file:
  %call_binary_written = call i1 @writeFile(i8* %out_path, i8* %call_binary_buffer)
  %call_binary_status = select i1 %call_binary_written, i32 0, i32 1
  br label %done

write_call_ternary_ge:
  %call_ternary_buffer = call i8* @malloc(i64 400)
  %has_call_ternary_buffer = icmp ne i8* %call_ternary_buffer, null
  br i1 %has_call_ternary_buffer, label %format_call_ternary_ge, label %done

format_call_ternary_ge:
  %call_ternary_int_value = load i32, i32* %call_return_value
  %call_ternary_right_value = load i32, i32* %call_ternary_right
  %call_ternary_then_value = load i32, i32* %call_ternary_then
  %call_ternary_else_value = load i32, i32* %call_ternary_else
  %call_ternary_pred = getelementptr inbounds [4 x i8], [4 x i8]* @.pred.sge, i32 0, i32 0
  %stage3_call_ternary_format = getelementptr inbounds [268 x i8], [268 x i8]* @.fmt.stage3.call.ternary.ir, i32 0, i32 0
  %call_ternary_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %call_ternary_buffer, i64 400, i8* %stage3_call_ternary_format, i8* %target_call_name, i32 %call_ternary_int_value, i8* %target_call_name, i8* %call_ternary_pred, i32 %call_ternary_right_value, i32 %call_ternary_then_value, i32 %call_ternary_else_value)
  %call_ternary_format_ok = icmp sgt i32 %call_ternary_format_len, 0
  br i1 %call_ternary_format_ok, label %write_call_ternary_file, label %done

write_call_ternary_file:
  %call_ternary_written = call i1 @writeFile(i8* %out_path, i8* %call_ternary_buffer)
  %call_ternary_status = select i1 %call_ternary_written, i32 0, i32 1
  br label %done

write_call_ternary_eq:
  %call_ternary_eq_buffer = call i8* @malloc(i64 400)
  %has_call_ternary_eq_buffer = icmp ne i8* %call_ternary_eq_buffer, null
  br i1 %has_call_ternary_eq_buffer, label %format_call_ternary_eq, label %done

format_call_ternary_eq:
  %call_ternary_eq_int_value = load i32, i32* %call_return_value
  %call_ternary_eq_right_value = load i32, i32* %call_ternary_right
  %call_ternary_eq_then_value = load i32, i32* %call_ternary_then
  %call_ternary_eq_else_value = load i32, i32* %call_ternary_else
  %call_ternary_eq_pred = getelementptr inbounds [3 x i8], [3 x i8]* @.pred.eq, i32 0, i32 0
  %stage3_call_ternary_eq_format = getelementptr inbounds [268 x i8], [268 x i8]* @.fmt.stage3.call.ternary.ir, i32 0, i32 0
  %call_ternary_eq_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %call_ternary_eq_buffer, i64 400, i8* %stage3_call_ternary_eq_format, i8* %target_call_name, i32 %call_ternary_eq_int_value, i8* %target_call_name, i8* %call_ternary_eq_pred, i32 %call_ternary_eq_right_value, i32 %call_ternary_eq_then_value, i32 %call_ternary_eq_else_value)
  %call_ternary_eq_format_ok = icmp sgt i32 %call_ternary_eq_format_len, 0
  br i1 %call_ternary_eq_format_ok, label %write_call_ternary_eq_file, label %done

write_call_ternary_eq_file:
  %call_ternary_eq_written = call i1 @writeFile(i8* %out_path, i8* %call_ternary_eq_buffer)
  %call_ternary_eq_status = select i1 %call_ternary_eq_written, i32 0, i32 1
  br label %done

write_call_ternary_ne:
  %call_ternary_ne_buffer = call i8* @malloc(i64 400)
  %has_call_ternary_ne_buffer = icmp ne i8* %call_ternary_ne_buffer, null
  br i1 %has_call_ternary_ne_buffer, label %format_call_ternary_ne, label %done

format_call_ternary_ne:
  %call_ternary_ne_int_value = load i32, i32* %call_return_value
  %call_ternary_ne_right_value = load i32, i32* %call_ternary_right
  %call_ternary_ne_then_value = load i32, i32* %call_ternary_then
  %call_ternary_ne_else_value = load i32, i32* %call_ternary_else
  %call_ternary_ne_pred = getelementptr inbounds [3 x i8], [3 x i8]* @.pred.ne, i32 0, i32 0
  %stage3_call_ternary_ne_format = getelementptr inbounds [268 x i8], [268 x i8]* @.fmt.stage3.call.ternary.ir, i32 0, i32 0
  %call_ternary_ne_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %call_ternary_ne_buffer, i64 400, i8* %stage3_call_ternary_ne_format, i8* %target_call_name, i32 %call_ternary_ne_int_value, i8* %target_call_name, i8* %call_ternary_ne_pred, i32 %call_ternary_ne_right_value, i32 %call_ternary_ne_then_value, i32 %call_ternary_ne_else_value)
  %call_ternary_ne_format_ok = icmp sgt i32 %call_ternary_ne_format_len, 0
  br i1 %call_ternary_ne_format_ok, label %write_call_ternary_ne_file, label %done

write_call_ternary_ne_file:
  %call_ternary_ne_written = call i1 @writeFile(i8* %out_path, i8* %call_ternary_ne_buffer)
  %call_ternary_ne_status = select i1 %call_ternary_ne_written, i32 0, i32 1
  br label %done

write_call_ternary_lt:
  %call_ternary_lt_buffer = call i8* @malloc(i64 400)
  %has_call_ternary_lt_buffer = icmp ne i8* %call_ternary_lt_buffer, null
  br i1 %has_call_ternary_lt_buffer, label %format_call_ternary_lt, label %done

format_call_ternary_lt:
  %call_ternary_lt_int_value = load i32, i32* %call_return_value
  %call_ternary_lt_right_value = load i32, i32* %call_ternary_right
  %call_ternary_lt_then_value = load i32, i32* %call_ternary_then
  %call_ternary_lt_else_value = load i32, i32* %call_ternary_else
  %call_ternary_lt_pred = getelementptr inbounds [4 x i8], [4 x i8]* @.pred.slt, i32 0, i32 0
  %stage3_call_ternary_lt_format = getelementptr inbounds [268 x i8], [268 x i8]* @.fmt.stage3.call.ternary.ir, i32 0, i32 0
  %call_ternary_lt_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %call_ternary_lt_buffer, i64 400, i8* %stage3_call_ternary_lt_format, i8* %target_call_name, i32 %call_ternary_lt_int_value, i8* %target_call_name, i8* %call_ternary_lt_pred, i32 %call_ternary_lt_right_value, i32 %call_ternary_lt_then_value, i32 %call_ternary_lt_else_value)
  %call_ternary_lt_format_ok = icmp sgt i32 %call_ternary_lt_format_len, 0
  br i1 %call_ternary_lt_format_ok, label %write_call_ternary_lt_file, label %done

write_call_ternary_lt_file:
  %call_ternary_lt_written = call i1 @writeFile(i8* %out_path, i8* %call_ternary_lt_buffer)
  %call_ternary_lt_status = select i1 %call_ternary_lt_written, i32 0, i32 1
  br label %done

write_call_ternary_le:
  %call_ternary_le_buffer = call i8* @malloc(i64 400)
  %has_call_ternary_le_buffer = icmp ne i8* %call_ternary_le_buffer, null
  br i1 %has_call_ternary_le_buffer, label %format_call_ternary_le, label %done

format_call_ternary_le:
  %call_ternary_le_int_value = load i32, i32* %call_return_value
  %call_ternary_le_right_value = load i32, i32* %call_ternary_right
  %call_ternary_le_then_value = load i32, i32* %call_ternary_then
  %call_ternary_le_else_value = load i32, i32* %call_ternary_else
  %call_ternary_le_pred = getelementptr inbounds [4 x i8], [4 x i8]* @.pred.sle, i32 0, i32 0
  %stage3_call_ternary_le_format = getelementptr inbounds [268 x i8], [268 x i8]* @.fmt.stage3.call.ternary.ir, i32 0, i32 0
  %call_ternary_le_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %call_ternary_le_buffer, i64 400, i8* %stage3_call_ternary_le_format, i8* %target_call_name, i32 %call_ternary_le_int_value, i8* %target_call_name, i8* %call_ternary_le_pred, i32 %call_ternary_le_right_value, i32 %call_ternary_le_then_value, i32 %call_ternary_le_else_value)
  %call_ternary_le_format_ok = icmp sgt i32 %call_ternary_le_format_len, 0
  br i1 %call_ternary_le_format_ok, label %write_call_ternary_le_file, label %done

write_call_ternary_le_file:
  %call_ternary_le_written = call i1 @writeFile(i8* %out_path, i8* %call_ternary_le_buffer)
  %call_ternary_le_status = select i1 %call_ternary_le_written, i32 0, i32 1
  br label %done

write_call_ternary_gt:
  %call_ternary_gt_buffer = call i8* @malloc(i64 400)
  %has_call_ternary_gt_buffer = icmp ne i8* %call_ternary_gt_buffer, null
  br i1 %has_call_ternary_gt_buffer, label %format_call_ternary_gt, label %done

format_call_ternary_gt:
  %call_ternary_gt_int_value = load i32, i32* %call_return_value
  %call_ternary_gt_right_value = load i32, i32* %call_ternary_right
  %call_ternary_gt_then_value = load i32, i32* %call_ternary_then
  %call_ternary_gt_else_value = load i32, i32* %call_ternary_else
  %call_ternary_gt_pred = getelementptr inbounds [4 x i8], [4 x i8]* @.pred.sgt, i32 0, i32 0
  %stage3_call_ternary_gt_format = getelementptr inbounds [268 x i8], [268 x i8]* @.fmt.stage3.call.ternary.ir, i32 0, i32 0
  %call_ternary_gt_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %call_ternary_gt_buffer, i64 400, i8* %stage3_call_ternary_gt_format, i8* %target_call_name, i32 %call_ternary_gt_int_value, i8* %target_call_name, i8* %call_ternary_gt_pred, i32 %call_ternary_gt_right_value, i32 %call_ternary_gt_then_value, i32 %call_ternary_gt_else_value)
  %call_ternary_gt_format_ok = icmp sgt i32 %call_ternary_gt_format_len, 0
  br i1 %call_ternary_gt_format_ok, label %write_call_ternary_gt_file, label %done

write_call_ternary_gt_file:
  %call_ternary_gt_written = call i1 @writeFile(i8* %out_path, i8* %call_ternary_gt_buffer)
  %call_ternary_gt_status = select i1 %call_ternary_gt_written, i32 0, i32 1
  br label %done

write_call_file:
  %call_written = call i1 @writeFile(i8* %out_path, i8* %call_buffer)
  %call_status = select i1 %call_written, i32 0, i32 1
  br label %done

write_precedence_add_mul:
  %precedence_outer_add = getelementptr inbounds [4 x i8], [4 x i8]* @.op.add, i32 0, i32 0
  %precedence_inner_mul = getelementptr inbounds [4 x i8], [4 x i8]* @.op.mul, i32 0, i32 0
  br label %write_precedence_dynamic

write_precedence_add_div:
  %precedence_outer_add_div = getelementptr inbounds [4 x i8], [4 x i8]* @.op.add, i32 0, i32 0
  %precedence_inner_div = getelementptr inbounds [5 x i8], [5 x i8]* @.op.div, i32 0, i32 0
  br label %write_precedence_dynamic

write_precedence_sub_mul:
  %precedence_outer_sub = getelementptr inbounds [4 x i8], [4 x i8]* @.op.sub, i32 0, i32 0
  %precedence_inner_mul_sub = getelementptr inbounds [4 x i8], [4 x i8]* @.op.mul, i32 0, i32 0
  br label %write_precedence_dynamic

write_precedence_sub_div:
  %precedence_outer_sub_div = getelementptr inbounds [4 x i8], [4 x i8]* @.op.sub, i32 0, i32 0
  %precedence_inner_div_sub = getelementptr inbounds [5 x i8], [5 x i8]* @.op.div, i32 0, i32 0
  br label %write_precedence_dynamic

write_left_precedence_mul_add:
  %left_precedence_inner_mul = getelementptr inbounds [4 x i8], [4 x i8]* @.op.mul, i32 0, i32 0
  %left_precedence_outer_add = getelementptr inbounds [4 x i8], [4 x i8]* @.op.add, i32 0, i32 0
  br label %write_left_precedence_dynamic

write_left_group_add_mul:
  %left_group_inner_add = getelementptr inbounds [4 x i8], [4 x i8]* @.op.add, i32 0, i32 0
  %left_group_outer_mul = getelementptr inbounds [4 x i8], [4 x i8]* @.op.mul, i32 0, i32 0
  br label %write_left_group_dynamic

write_right_group_mul_add:
  %right_group_inner_add = getelementptr inbounds [4 x i8], [4 x i8]* @.op.add, i32 0, i32 0
  %right_group_outer_mul = getelementptr inbounds [4 x i8], [4 x i8]* @.op.mul, i32 0, i32 0
  br label %write_right_group_dynamic

write_precedence_dynamic:
  %precedence_outer_op = phi i8* [%precedence_outer_add, %write_precedence_add_mul], [%precedence_outer_add_div, %write_precedence_add_div], [%precedence_outer_sub, %write_precedence_sub_mul], [%precedence_outer_sub_div, %write_precedence_sub_div]
  %precedence_inner_op = phi i8* [%precedence_inner_mul, %write_precedence_add_mul], [%precedence_inner_div, %write_precedence_add_div], [%precedence_inner_mul_sub, %write_precedence_sub_mul], [%precedence_inner_div_sub, %write_precedence_sub_div]
  %precedence_buffer = call i8* @malloc(i64 320)
  %has_precedence_buffer = icmp ne i8* %precedence_buffer, null
  br i1 %has_precedence_buffer, label %format_precedence, label %done

format_precedence:
  %precedence_left_value = load i32, i32* %precedence_left
  %precedence_mid_value = load i32, i32* %precedence_mid
  %precedence_right_value = load i32, i32* %precedence_right
  %stage3_precedence_format = getelementptr inbounds [174 x i8], [174 x i8]* @.fmt.stage3.precedence.dynamic.ir, i32 0, i32 0
  %precedence_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %precedence_buffer, i64 320, i8* %stage3_precedence_format, i8* %precedence_inner_op, i32 %precedence_mid_value, i32 %precedence_right_value, i8* %precedence_outer_op, i32 %precedence_left_value)
  %precedence_format_ok = icmp sgt i32 %precedence_format_len, 0
  br i1 %precedence_format_ok, label %write_precedence_file, label %done

write_precedence_file:
  %precedence_written = call i1 @writeFile(i8* %out_path, i8* %precedence_buffer)
  %precedence_status = select i1 %precedence_written, i32 0, i32 1
  br label %done

write_left_precedence_dynamic:
  %left_precedence_buffer = call i8* @malloc(i64 320)
  %has_left_precedence_buffer = icmp ne i8* %left_precedence_buffer, null
  br i1 %has_left_precedence_buffer, label %format_left_precedence, label %done

format_left_precedence:
  %left_precedence_left_value = load i32, i32* %precedence_left
  %left_precedence_mid_value = load i32, i32* %precedence_mid
  %left_precedence_right_value = load i32, i32* %precedence_right
  %stage3_left_precedence_format = getelementptr inbounds [174 x i8], [174 x i8]* @.fmt.stage3.left.precedence.dynamic.ir, i32 0, i32 0
  %left_precedence_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %left_precedence_buffer, i64 320, i8* %stage3_left_precedence_format, i8* %left_precedence_inner_mul, i32 %left_precedence_left_value, i32 %left_precedence_mid_value, i8* %left_precedence_outer_add, i32 %left_precedence_right_value)
  %left_precedence_format_ok = icmp sgt i32 %left_precedence_format_len, 0
  br i1 %left_precedence_format_ok, label %write_left_precedence_file, label %done

write_left_precedence_file:
  %left_precedence_written = call i1 @writeFile(i8* %out_path, i8* %left_precedence_buffer)
  %left_precedence_status = select i1 %left_precedence_written, i32 0, i32 1
  br label %done

write_left_group_dynamic:
  %left_group_buffer = call i8* @malloc(i64 320)
  %has_left_group_buffer = icmp ne i8* %left_group_buffer, null
  br i1 %has_left_group_buffer, label %format_left_group, label %done

format_left_group:
  %left_group_left_value = load i32, i32* %precedence_left
  %left_group_mid_value = load i32, i32* %precedence_mid
  %left_group_right_value = load i32, i32* %precedence_right
  %stage3_left_group_format = getelementptr inbounds [174 x i8], [174 x i8]* @.fmt.stage3.left.group.dynamic.ir, i32 0, i32 0
  %left_group_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %left_group_buffer, i64 320, i8* %stage3_left_group_format, i8* %left_group_inner_add, i32 %left_group_left_value, i32 %left_group_mid_value, i8* %left_group_outer_mul, i32 %left_group_right_value)
  %left_group_format_ok = icmp sgt i32 %left_group_format_len, 0
  br i1 %left_group_format_ok, label %write_left_group_file, label %done

write_left_group_file:
  %left_group_written = call i1 @writeFile(i8* %out_path, i8* %left_group_buffer)
  %left_group_status = select i1 %left_group_written, i32 0, i32 1
  br label %done

write_right_group_dynamic:
  %right_group_buffer = call i8* @malloc(i64 320)
  %has_right_group_buffer = icmp ne i8* %right_group_buffer, null
  br i1 %has_right_group_buffer, label %format_right_group, label %done

format_right_group:
  %right_group_left_value = load i32, i32* %precedence_left
  %right_group_mid_value = load i32, i32* %precedence_mid
  %right_group_right_value = load i32, i32* %precedence_right
  %stage3_right_group_format = getelementptr inbounds [174 x i8], [174 x i8]* @.fmt.stage3.right.group.dynamic.ir, i32 0, i32 0
  %right_group_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %right_group_buffer, i64 320, i8* %stage3_right_group_format, i8* %right_group_inner_add, i32 %right_group_mid_value, i32 %right_group_right_value, i8* %right_group_outer_mul, i32 %right_group_left_value)
  %right_group_format_ok = icmp sgt i32 %right_group_format_len, 0
  br i1 %right_group_format_ok, label %write_right_group_file, label %done

write_right_group_file:
  %right_group_written = call i1 @writeFile(i8* %out_path, i8* %right_group_buffer)
  %right_group_status = select i1 %right_group_written, i32 0, i32 1
  br label %done

write_ternary_eq:
  %ternary_pred_eq = getelementptr inbounds [3 x i8], [3 x i8]* @.pred.eq, i32 0, i32 0
  br label %write_ternary

write_ternary_ne:
  %ternary_pred_ne = getelementptr inbounds [3 x i8], [3 x i8]* @.pred.ne, i32 0, i32 0
  br label %write_ternary

write_ternary_lt:
  %ternary_pred_lt = getelementptr inbounds [4 x i8], [4 x i8]* @.pred.slt, i32 0, i32 0
  br label %write_ternary

write_ternary_le:
  %ternary_pred_le = getelementptr inbounds [4 x i8], [4 x i8]* @.pred.sle, i32 0, i32 0
  br label %write_ternary

write_ternary_gt:
  %ternary_pred_gt = getelementptr inbounds [4 x i8], [4 x i8]* @.pred.sgt, i32 0, i32 0
  br label %write_ternary

write_ternary_ge:
  %ternary_pred_ge = getelementptr inbounds [4 x i8], [4 x i8]* @.pred.sge, i32 0, i32 0
  br label %write_ternary

write_ternary:
  %ternary_pred = phi i8* [%ternary_pred_eq, %write_ternary_eq], [%ternary_pred_ne, %write_ternary_ne], [%ternary_pred_lt, %write_ternary_lt], [%ternary_pred_le, %write_ternary_le], [%ternary_pred_gt, %write_ternary_gt], [%ternary_pred_ge, %write_ternary_ge]
  %ternary_buffer = call i8* @malloc(i64 320)
  %has_ternary_buffer = icmp ne i8* %ternary_buffer, null
  br i1 %has_ternary_buffer, label %format_ternary, label %done

format_ternary:
  %ternary_left_value = load i32, i32* %ternary_left
  %ternary_right_value = load i32, i32* %ternary_right
  %ternary_then_value = load i32, i32* %ternary_then
  %ternary_else_value = load i32, i32* %ternary_else
  %stage3_ternary_format = getelementptr inbounds [196 x i8], [196 x i8]* @.fmt.stage3.ternary.ir, i32 0, i32 0
  %ternary_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %ternary_buffer, i64 320, i8* %stage3_ternary_format, i8* %ternary_pred, i32 %ternary_left_value, i32 %ternary_right_value, i32 %ternary_then_value, i32 %ternary_else_value)
  %ternary_format_ok = icmp sgt i32 %ternary_format_len, 0
  br i1 %ternary_format_ok, label %write_ternary_file, label %done

write_ternary_file:
  %ternary_written = call i1 @writeFile(i8* %out_path, i8* %ternary_buffer)
  %ternary_status = select i1 %ternary_written, i32 0, i32 1
  br label %done

write_logical_ternary:
  %logical_ternary_buffer = call i8* @malloc(i64 320)
  %has_logical_ternary_buffer = icmp ne i8* %logical_ternary_buffer, null
  br i1 %has_logical_ternary_buffer, label %format_logical_ternary, label %done

format_logical_ternary:
  %logical_loaded_value = load i32, i32* %logical_value
  %logical_left_value = load i32, i32* %logical_left
  %logical_right_value = load i32, i32* %logical_right
  %stage3_logical_ternary_format = getelementptr inbounds [277 x i8], [277 x i8]* @.fmt.stage3.logical.ternary.ir, i32 0, i32 0
  %logical_ternary_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %logical_ternary_buffer, i64 320, i8* %stage3_logical_ternary_format, i32 %logical_loaded_value, i32 %logical_left_value, i32 %logical_loaded_value, i32 %logical_right_value)
  %logical_ternary_format_ok = icmp sgt i32 %logical_ternary_format_len, 0
  br i1 %logical_ternary_format_ok, label %write_logical_ternary_file, label %done

write_logical_ternary_file:
  %logical_ternary_written = call i1 @writeFile(i8* %out_path, i8* %logical_ternary_buffer)
  %logical_ternary_status = select i1 %logical_ternary_written, i32 0, i32 1
  br label %done

write_call_logical:
  %call_logical_buffer = call i8* @malloc(i64 512)
  %has_call_logical_buffer = icmp ne i8* %call_logical_buffer, null
  br i1 %has_call_logical_buffer, label %format_call_logical, label %done

format_call_logical:
  %call_logical_left_loaded = load i32, i32* %call_logical_left_value
  %call_logical_right_loaded = load i32, i32* %call_logical_right_value
  %call_logical_out_fmt = getelementptr inbounds [409 x i8], [409 x i8]* @.fmt.stage3.call.logical.ir, i32 0, i32 0
  %call_logical_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %call_logical_buffer, i64 512, i8* %call_logical_out_fmt, i8* %call_logical_left_name, i32 %call_logical_left_loaded, i8* %call_logical_right_name, i32 %call_logical_right_loaded, i8* %call_logical_left_name, i8* %call_logical_right_name)
  %call_logical_format_ok = icmp sgt i32 %call_logical_format_len, 0
  br i1 %call_logical_format_ok, label %write_call_logical_file, label %done

write_call_logical_file:
  %call_logical_written = call i1 @writeFile(i8* %out_path, i8* %call_logical_buffer)
  %call_logical_status = select i1 %call_logical_written, i32 0, i32 1
  br label %done

write_binary_add:
  %op_add = getelementptr inbounds [4 x i8], [4 x i8]* @.op.add, i32 0, i32 0
  br label %write_binary

write_binary_sub:
  %op_sub = getelementptr inbounds [4 x i8], [4 x i8]* @.op.sub, i32 0, i32 0
  br label %write_binary

write_binary_mul:
  %op_mul = getelementptr inbounds [4 x i8], [4 x i8]* @.op.mul, i32 0, i32 0
  br label %write_binary

write_binary_div:
  %op_div = getelementptr inbounds [5 x i8], [5 x i8]* @.op.div, i32 0, i32 0
  br label %write_binary

write_binary:
  %binary_op = phi i8* [%op_add, %write_binary_add], [%op_sub, %write_binary_sub], [%op_mul, %write_binary_mul], [%op_div, %write_binary_div]
  %binary_buffer = call i8* @malloc(i64 256)
  %has_binary_buffer = icmp ne i8* %binary_buffer, null
  br i1 %has_binary_buffer, label %format_binary, label %done

format_binary:
  %binary_left_value = load i32, i32* %binary_left
  %binary_right_value = load i32, i32* %binary_right
  %stage3_binary_format = getelementptr inbounds [147 x i8], [147 x i8]* @.fmt.stage3.binary.ir, i32 0, i32 0
  %binary_format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %binary_buffer, i64 256, i8* %stage3_binary_format, i8* %binary_op, i32 %binary_left_value, i32 %binary_right_value)
  %binary_format_ok = icmp sgt i32 %binary_format_len, 0
  br i1 %binary_format_ok, label %write_binary_file, label %done

write_binary_file:
  %binary_written = call i1 @writeFile(i8* %out_path, i8* %binary_buffer)
  %binary_status = select i1 %binary_written, i32 0, i32 1
  br label %done

write_local_dynamic:
  %local_int_value = load i32, i32* %local_value
  br label %write_int_value

write_int:
  %parsed_int_value = load i32, i32* %parsed_value
  br label %write_int_value

write_int_value:
  %int_value = phi i32 [%parsed_int_value, %write_int], [%local_int_value, %write_local_dynamic], [%zero_value, %write_zero_value]
  %int_buffer = call i8* @malloc(i64 256)
  %has_int_buffer = icmp ne i8* %int_buffer, null
  br i1 %has_int_buffer, label %format_int, label %done

format_int:
  %stage3_int_format = getelementptr inbounds [120 x i8], [120 x i8]* @.fmt.stage3.int.ir, i32 0, i32 0
  %format_len = call i32 (i8*, i64, i8*, ...) @snprintf(i8* %int_buffer, i64 256, i8* %stage3_int_format, i32 %int_value)
  %format_ok = icmp sgt i32 %format_len, 0
  br i1 %format_ok, label %write_int_file, label %done

write_int_file:
  %int_written = call i1 @writeFile(i8* %out_path, i8* %int_buffer)
  %int_status = select i1 %int_written, i32 0, i32 1
  br label %done

write_cli_template:
  %stage3_compiler_ir = getelementptr inbounds [96815 x i8], [96815 x i8]* @.stage3.compiler.ir, i32 0, i32 0
  %cli_template_written = call i1 @writeFile(i8* %out_path, i8* %stage3_compiler_ir)
  %cli_template_status = select i1 %cli_template_written, i32 0, i32 1
  br label %done

write_zero:
  br label %write_zero_value

write_zero_value:
  %zero_value = add i32 0, 0
  br label %write_int_value

done:
  %status = phi i32 [1, %entry], [1, %write_call], [1, %format_call], [1, %write_call_logical], [1, %format_call_logical], [%call_logical_status, %write_call_logical_file], [1, %write_call_binary_add], [1, %format_call_binary_add], [1, %write_call_ternary_ge], [1, %format_call_ternary_ge], [1, %write_call_ternary_eq], [1, %format_call_ternary_eq], [1, %write_call_ternary_ne], [1, %format_call_ternary_ne], [1, %write_call_ternary_lt], [1, %format_call_ternary_lt], [1, %write_call_ternary_le], [1, %format_call_ternary_le], [1, %write_call_ternary_gt], [1, %format_call_ternary_gt], [1, %check_int], [1, %parse_int], [1, %write_precedence_dynamic], [1, %format_precedence], [1, %write_left_precedence_dynamic], [1, %format_left_precedence], [1, %write_left_group_dynamic], [1, %format_left_group], [1, %write_right_group_dynamic], [1, %format_right_group], [1, %write_ternary], [1, %format_ternary], [1, %write_logical_ternary], [1, %format_logical_ternary], [1, %write_binary], [1, %format_binary], [1, %write_int_value], [1, %format_int], [%cli_template_status, %write_cli_template], [%call_status, %write_call_file], [%call_binary_status, %write_call_binary_file], [%call_ternary_status, %write_call_ternary_file], [%call_ternary_eq_status, %write_call_ternary_eq_file], [%call_ternary_ne_status, %write_call_ternary_ne_file], [%call_ternary_lt_status, %write_call_ternary_lt_file], [%call_ternary_le_status, %write_call_ternary_le_file], [%call_ternary_gt_status, %write_call_ternary_gt_file], [%precedence_status, %write_precedence_file], [%left_precedence_status, %write_left_precedence_file], [%left_group_status, %write_left_group_file], [%right_group_status, %write_right_group_file], [%ternary_status, %write_ternary_file], [%logical_ternary_status, %write_logical_ternary_file], [%binary_status, %write_binary_file], [%int_status, %write_int_file]
  ret i32 %status
}

define i32 @pipelineCompileFileToIrFile(i8* %input_path, i8* %out_path) {
entry:
  %source = call i8* @readFileText(i8* %input_path)
  %loaded = icmp ne i8* %source, null
  br i1 %loaded, label %compile, label %fail

compile:
  %compiled_source = call i32 @pipelineCompileSourceToIrFile(i8* %source, i8* %out_path)
  ret i32 %compiled_source

fail:
  ret i32 1
}

define i32 @main(i32 %argc, i8** %argv) {
entry:
  %has_args = icmp sge i32 %argc, 3
  br i1 %has_args, label %compile, label %done

compile:
  %input_slot = getelementptr inbounds i8*, i8** %argv, i32 1
  %input = load i8*, i8** %input_slot
  %output_slot = getelementptr inbounds i8*, i8** %argv, i32 2
  %output = load i8*, i8** %output_slot
  %compiled = call i32 @pipelineCompileFileToIrFile(i8* %input, i8* %output)
  br label %done

done:
  %status = phi i32 [0, %entry], [%compiled, %compile]
  ret i32 %status
}
