import ast
import operator

from langchain_core.tools import tool

# Allow basic mathematical operations
ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos
}

def safe_calculate(expression):
    
    def evaluate(node):
        
        if isinstance(node, ast.Constant):
            
            if type(node.value) in (int, float):
                return node.value
            
            raise ValueError("Invalid number")
        
        if isinstance(node, ast.BinOp):
            
            operation = ALLOWED_OPERATORS.get(
                type(node.op)
            )
            
            if operation is None:
                raise ValueError("Unsupported operator")
            
            left = evaluate(node.left)
            right = evaluate(node.right)
            
            if isinstance(node.op, ast.Pow):
                if abs(right) > 10 or abs(left) > 1e100:
                    raise ValueError("Exponent too large")
                
            result = operation(left, right)
            
            if isinstance(result, complex) or abs(result) > 1e100:
                raise ValueError("Result out of range")
            
            return result
        
        if isinstance(node, ast.UnaryOp):
            operation = ALLOWED_OPERATORS.get(
                type(node.op)
            )
            
            if operation is None:
                raise ValueError("Unsupported operator")
            return operation(evaluate(node.operand))
        
        raise ValueError("Invalid mathematical expression")
    
    if len(expression) > 200:
        raise ValueError("Expression too long")
    
    tree = ast.parse(expression, mode="eval")
    
    return evaluate(tree.body)

@tool
def calculator(expression: str) -> str:
    """
    Perform mathematical calculations.
    
    Use this tool when the user asks for
    arithmetic calculations.
    
    Example:
    50000 * 1.08
    """
    
    try:
        
        result = safe_calculate(expression)
        
        return str(result)
    except Exception as error:
        
        return f"Calculation error: {error}"
    
from app.rag.qa import answer_with_rag

@tool
def search_knowledge_base(question: str) -> str:
    """
    Search the user's uploaded PDF documents
    and answer questions using their content.
    
    Use this tool whenever the user asks about
    information contained in uploaded documents.
    
    Input:
    question: The question to search for.
    
    Returns:
    Answer based on retrieved document context
    along with available source references.
    """
    
    result = answer_with_rag(question)
    
    answer = result["answer"]
    
    sources = result["sources"]
    
    source_details = []
    
    for source in sources:
        source_details.append(
            f"File: {source['source']}, "
            f"Page: {source['page']}"
        )
    return (
        f"Answer: {answer}\n\n"
        f"Sources:\n" +
        "\n".join(source_details)
    )
    
# Register all tools in one list
tools = [
    calculator,
    search_knowledge_base
]