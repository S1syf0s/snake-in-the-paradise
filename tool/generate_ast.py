import sys

class GenerateAst:

    @staticmethod
    def main(args: list[str]):
        
        if len(args) != 1:
            print("Usage: generate_ast <output directory>", file=sys.stderr)
            sys.exit(64)

        output_dir = args[0]

        GenerateAst._define_ast(output_dir, "Expr", [
            "Assing      : Token name, Expr value",
            "Binary      : Expr left, Token operator, Expr right",
            "Call        : Expr callee, Token paren, list[expr] arguments", 
            "Get         : Expr objectt, Token name",
            "Grouping    : Expr expression",
            "Literal     : object value",
            "Logical     : Expr left, Token operator, Expr right",
            "Super       : Token keyword, Token method",
            "Set         : Expr objectt, Token name, Expr value",
            "This        : Token keyword",
            "Conditional : Expr condition, Expr then_branch, Expr else_branch",
            "Unary       : Token operator, Expr right",
            "Variable    : Token name"
        ])

        GenerateAst._define_ast(output_dir, "Stmt", [
            "Block       : list[Stmt] statements",
            "Function    : Token name, list[Token] params, list[Stmt] body",
            "Class       : Token name, Variable superclass, list[Function] methods",
            "Expression  : Expr expression",
            "If          : Expr condition, Stmt then_branch, Stmt else_branch",
            "Print       : Expr expression",
            "Return      : Token keyword, Expr value",
            "Var         : Token name, Expr initializer",
            "While       : Expr condition, Stmt body",
            "Break       : Token keyword"
        ])

    @staticmethod
    def _define_ast(output_dir: str, base_name: str, types: list[str]):

        path = output_dir + "/" + base_name.lower() + ".py"
        
        with open(path, "w", encoding="utf-8") as writer:
            
            writer.write("from dataclasses import dataclass\n")
            writer.write("from snake_token import Token\n\n")

            writer.write(f"class {base_name}:\n")
            writer.write("    pass\n\n")

            for type_def in types:
                class_name = type_def.split(":")[0].strip()
                fields = type_def.split(":")[1].strip()
                GenerateAst._define_type(writer, base_name, class_name, fields)

    @staticmethod
    def _define_type(writer, base_name: str, class_name: str, field_list: str):
        
        writer.write("@dataclass")
        
        if class_name == "Assing" or class_name == "Variable" or class_name == "This" or class_name == "Super":
            
            writer.write("(eq=False)")
        
        writer.write("\n")

        writer.write(f"class {class_name}({base_name}):\n")
        
        fields = field_list.split(", ")
      
        for field in fields:
            field = field.split(" ")
            writer.write(f"    {field[1]}: {field[0]}\n")
                
        writer.write("\n")

if __name__== "__main__":
    
    GenerateAst.main(sys.argv[1])


