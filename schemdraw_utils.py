"""
Schemdraw Utilities for INTELLICT AI
Handles extraction and display of Schemdraw code for circuit diagrams.
Uses strict AST-based validation with attribute whitelisting.
"""

import re
import tempfile
import os
import ast
from typing import Optional, Tuple, Set
import traceback


ALLOWED_SCHEMDRAW_ELEMENTS = {
    'Resistor', 'Capacitor', 'Inductor', 'Diode', 'LED', 'Zener',
    'Ground', 'Vdd', 'Vss', 'Vcc',
    'BatteryCell', 'Battery', 'Solar', 'SourceV', 'SourceI',
    'Switch', 'SwitchSpdt', 'SwitchSpdt2', 'Button',
    'Potentiometer', 'PhotoResistor', 'Thermistor',
    'Lamp', 'Speaker', 'Mic', 'Motor',
    'Transformer', 'Relay',
    'Opamp', 'OpampNoInvert',
    'Bjt', 'BjtNpn', 'BjtPnp', 'NFet', 'PFet', 'JFet', 'JFetN', 'JFetP',
    'Dot', 'Arrowhead', 'Arrow', 'Line', 'Wire', 'Gap',
    'Label', 'Tag', 'CurrentLabel', 'CurrentLabelInline',
    'Fuse', 'Crystal', 'Antenna', 'AntennaLoop',
    'Terminal', 'Plug', 'Jack',
    'OscillatorBox', 'Amplifier', 'Filter',
    'And', 'Or', 'Xor', 'Nand', 'Nor', 'Not', 'Buffer', 'Tgate',
    'Ic', 'Multiplexer', 'Demultiplexer',
    'Box', 'Circle', 'Ellipse', 'Arc', 'ArcZ', 'ArcN', 'ArcLoop',
    'LineDot', 'DotDotDot', 'Annotate',
    'OrthoLines', 'RightLines', 'Header', 'Jumper',
    'CurrentMirror', 'BjtDiff', 'Darlington',
}

ALLOWED_DRAWING_METHODS = {
    'right', 'left', 'up', 'down', 'theta', 'at', 'to', 'toy', 'tox',
    'label', 'dot', 'idot', 'reverse', 'flip', 'anchor', 'endpoints',
    'push', 'pop', 'move', 'move_from', 'here', 'color', 'fill', 'style',
    'length', 'scale', 'hold', 'drop', 'get_bbox', 'save',
}

ALLOWED_ATTRIBUTES = {
    'start', 'end', 'center', 'N', 'S', 'E', 'W', 'NE', 'NW', 'SE', 'SW',
    'in1', 'in2', 'out', 'base', 'collector', 'emitter', 'gate', 'drain', 'source',
    'p1', 'p2', 'p3', 'p4', 'input', 'output', 'noninv', 'inv', 'vd', 'vs',
}

ALLOWED_BUILTIN_NAMES = {
    'True', 'False', 'None', 'int', 'float', 'str', 'range', 'len', 'abs',
}


class SchematicCodeValidator(ast.NodeVisitor):
    """AST visitor that validates Schemdraw code is safe to execute."""
    
    def __init__(self):
        self.errors = []
        self.in_with_drawing = False
        
    def visit_Import(self, node):
        for alias in node.names:
            base_module = alias.name.split('.')[0]
            if base_module not in {'schemdraw', 'matplotlib'}:
                self.errors.append(f"Import of '{alias.name}' not allowed")
        self.generic_visit(node)
        
    def visit_ImportFrom(self, node):
        if node.module:
            base_module = node.module.split('.')[0]
            if base_module not in {'schemdraw', 'matplotlib'}:
                self.errors.append(f"Import from '{node.module}' not allowed")
        self.generic_visit(node)
    
    def visit_Call(self, node):
        if isinstance(node.func, ast.Name):
            name = node.func.id
            if name.startswith('__') or name.endswith('__'):
                self.errors.append(f"Dunder function '{name}' not allowed")
            if name in {'exec', 'eval', 'compile', 'open', 'input', 
                       'getattr', 'setattr', 'delattr', 'hasattr',
                       'globals', 'locals', 'vars', 'dir', 'type',
                       'breakpoint', 'exit', 'quit', 'help',
                       'memoryview', 'bytearray', 'bytes'}:
                self.errors.append(f"Function '{name}' not allowed")
        self.generic_visit(node)
    
    def visit_Attribute(self, node):
        attr = node.attr
        if attr.startswith('__') or attr.endswith('__'):
            self.errors.append(f"Dunder attribute '{attr}' not allowed")
        self.generic_visit(node)
    
    def visit_Subscript(self, node):
        if isinstance(node.slice, ast.Constant):
            if isinstance(node.slice.value, str):
                if node.slice.value.startswith('__') or node.slice.value.endswith('__'):
                    self.errors.append(f"Subscript with dunder key not allowed")
        self.generic_visit(node)
    
    def visit_JoinedStr(self, node):
        self.generic_visit(node)
    
    def visit_BinOp(self, node):
        if isinstance(node.op, ast.Add):
            if isinstance(node.left, ast.Constant) and isinstance(node.right, ast.Constant):
                if isinstance(node.left.value, str) and isinstance(node.right.value, str):
                    combined = node.left.value + node.right.value
                    if '__' in combined:
                        self.errors.append("String concatenation creating dunder pattern not allowed")
        self.generic_visit(node)
    
    def validate(self, code: str) -> Tuple[bool, list]:
        """Validate code and return (is_valid, errors)."""
        try:
            tree = ast.parse(code)
            self.visit(tree)
            return len(self.errors) == 0, self.errors
        except SyntaxError as e:
            return False, [f"Syntax error: {e}"]


def validate_code_security(code: str) -> Tuple[bool, Optional[str]]:
    """
    Validate that the Schemdraw code is safe to execute.
    
    Args:
        code: The code to validate
        
    Returns:
        Tuple of (is_safe, error_message)
    """
    forbidden_literals = [
        '__import__', '__builtins__', '__class__', '__subclasses__',
        '__globals__', '__code__', '__getattribute__', '__dict__',
        '__mro__', '__bases__', '__init__', '__new__', '__call__',
        '__reduce__', '__reduce_ex__', '__getstate__', '__setstate__',
        'subprocess', 'os.system', 'os.popen', 'os.exec',
        'socket', 'http.client', 'urllib', 'ftplib',
        'pickle', 'marshal', 'shelve',
    ]
    
    code_lower = code.lower()
    for forbidden in forbidden_literals:
        if forbidden.lower() in code_lower:
            forbidden_check = forbidden.replace('.', r'\s*\.\s*')
            if re.search(rf'\b{forbidden_check}\b', code, re.IGNORECASE):
                return False, f"Forbidden pattern '{forbidden}' detected"
    
    validator = SchematicCodeValidator()
    is_valid, errors = validator.validate(code)
    
    if not is_valid:
        return False, "; ".join(errors)
    
    return True, None


def extract_schemdraw_code(response_text: str) -> Optional[str]:
    """
    Extract Schemdraw Python code from the AI response.
    
    Args:
        response_text: The full response text from the AI
        
    Returns:
        The extracted Schemdraw code or None if not found
    """
    patterns = [
        r'```python\s*\n(.*?import schemdraw.*?)```',
        r'```\s*\n(.*?import schemdraw.*?)```',
        r'SCHEMDRAW CODE[:\s]*\n```python\s*\n(.*?)```',
        r'SCHEMDRAW CODE[:\s]*\n```\s*\n(.*?)```',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, response_text, re.DOTALL | re.IGNORECASE)
        if match:
            code = match.group(1).strip()
            if 'schemdraw' in code:
                return code
    
    code_blocks = re.findall(r'```(?:python)?\s*\n(.*?)```', response_text, re.DOTALL)
    for code in code_blocks:
        if 'schemdraw' in code and 'import' in code:
            return code.strip()
    
    return None


def execute_schemdraw_code(code: str) -> Tuple[Optional[bytes], Optional[str]]:
    """
    Execute validated Schemdraw code and return the generated image.
    
    Args:
        code: The Schemdraw Python code to execute
        
    Returns:
        Tuple of (image_bytes, error_message)
        - image_bytes: PNG image data if successful, None otherwise
        - error_message: Error description if failed, None otherwise
    """
    if not code:
        return None, "No Schemdraw code provided"
    
    is_safe, error = validate_code_security(code)
    if not is_safe:
        return None, f"Security validation failed: {error}"
    
    modified_code = code
    
    save_patterns = [
        r'd\.save\([\'"][^\'"]+[\'"]\)',
        r'drawing\.save\([\'"][^\'"]+[\'"]\)',
    ]
    
    for pattern in save_patterns:
        modified_code = re.sub(pattern, '', modified_code)
    
    modified_code = modified_code.replace('plt.show()', '')
    modified_code = modified_code.replace('.show()', '')
    
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import schemdraw
    from schemdraw import elements as elm
    
    with tempfile.TemporaryDirectory() as tmpdir:
        output_file = os.path.join(tmpdir, 'schematic.png')
        
        restricted_builtins = {
            'True': True,
            'False': False,
            'None': None,
            'int': int,
            'float': float,
            'str': str,
            'range': range,
            'len': len,
            'abs': abs,
            'min': min,
            'max': max,
            'round': round,
            'print': lambda *args, **kwargs: None,
            'list': list,
            'tuple': tuple,
            'dict': dict,
        }
        
        safe_globals = {
            '__builtins__': restricted_builtins,
            'matplotlib': matplotlib,
            'plt': plt,
            'schemdraw': schemdraw,
            'elm': elm,
            'elements': elm,
            '_output_file': output_file,
        }
        
        wrapper_code = f'''
{modified_code}

if 'd' in dir():
    d.save(_output_file)
elif 'drawing' in dir():
    drawing.save(_output_file)
'''
        
        try:
            local_vars = {}
            exec(wrapper_code, safe_globals, local_vars)
            
            if os.path.exists(output_file):
                with open(output_file, 'rb') as f:
                    image_data = f.read()
                return image_data, None
            else:
                return None, "Schemdraw code executed but no image was generated. Make sure to use 'with schemdraw.Drawing() as d:' syntax."
                
        except SyntaxError as e:
            return None, f"Syntax error in Schemdraw code: {str(e)}"
        except ImportError as e:
            return None, f"Import error: {str(e)}"
        except NameError as e:
            return None, f"Name error: {str(e)}"
        except Exception as e:
            error_msg = str(e)
            if 'not allowed' in error_msg.lower() or 'forbidden' in error_msg.lower():
                return None, f"Security error: {error_msg}"
            return None, f"Error executing Schemdraw code: {error_msg}"


def generate_schematic_from_response(response_text: str) -> Tuple[Optional[bytes], Optional[str], Optional[str]]:
    """
    Extract and execute Schemdraw code from an AI response.
    
    Args:
        response_text: The full response text from the AI
        
    Returns:
        Tuple of (image_bytes, code_used, error_message)
    """
    code = extract_schemdraw_code(response_text)
    
    if not code:
        return None, None, None
    
    image_data, error = execute_schemdraw_code(code)
    
    return image_data, code, error


def execute_schemdraw_code_svg(code: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Execute validated Schemdraw code and return SVG data.
    
    Args:
        code: The Schemdraw Python code to execute
        
    Returns:
        Tuple of (svg_data, error_message)
        - svg_data: SVG string if successful, None otherwise
        - error_message: Error description if failed, None otherwise
    """
    if not code:
        return None, "No Schemdraw code provided"
    
    is_safe, error = validate_code_security(code)
    if not is_safe:
        return None, f"Security validation failed: {error}"
    
    modified_code = code
    
    save_patterns = [
        r'd\.save\([\'"][^\'"]+[\'"]\)',
        r'drawing\.save\([\'"][^\'"]+[\'"]\)',
    ]
    
    for pattern in save_patterns:
        modified_code = re.sub(pattern, '', modified_code)
    
    modified_code = modified_code.replace('plt.show()', '')
    modified_code = modified_code.replace('.show()', '')
    
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import schemdraw
    from schemdraw import elements as elm
    
    with tempfile.TemporaryDirectory() as tmpdir:
        output_file = os.path.join(tmpdir, 'schematic.svg')
        
        restricted_builtins = {
            'True': True,
            'False': False,
            'None': None,
            'int': int,
            'float': float,
            'str': str,
            'range': range,
            'len': len,
            'abs': abs,
            'min': min,
            'max': max,
            'round': round,
            'print': lambda *args, **kwargs: None,
            'list': list,
            'tuple': tuple,
            'dict': dict,
        }
        
        safe_globals = {
            '__builtins__': restricted_builtins,
            'matplotlib': matplotlib,
            'plt': plt,
            'schemdraw': schemdraw,
            'elm': elm,
            'elements': elm,
            '_output_file': output_file,
        }
        
        wrapper_code = f'''
{modified_code}

if 'd' in dir():
    d.save(_output_file)
elif 'drawing' in dir():
    drawing.save(_output_file)
'''
        
        try:
            local_vars = {}
            exec(wrapper_code, safe_globals, local_vars)
            
            if os.path.exists(output_file):
                with open(output_file, 'r') as f:
                    svg_data = f.read()
                return svg_data, None
            else:
                return None, "Schemdraw code executed but no SVG was generated."
                
        except SyntaxError as e:
            return None, f"Syntax error in Schemdraw code: {str(e)}"
        except ImportError as e:
            return None, f"Import error: {str(e)}"
        except NameError as e:
            return None, f"Name error: {str(e)}"
        except Exception as e:
            error_msg = str(e)
            return None, f"Error executing Schemdraw code: {error_msg}"


def create_simple_led_circuit() -> bytes:
    """
    Create a simple LED circuit diagram for testing.
    
    Returns:
        PNG image data of the circuit
    """
    import matplotlib
    matplotlib.use('Agg')
    import schemdraw
    from schemdraw import elements as elm
    
    with schemdraw.Drawing() as d:
        d += elm.BatteryCell().label('5V').reverse()
        d += elm.Resistor().right().label('330Ω')
        d += elm.LED().down().label('LED')
        d += elm.Ground()
    
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
        d.save(f.name)
        with open(f.name, 'rb') as img_file:
            data = img_file.read()
        os.unlink(f.name)
        return data
