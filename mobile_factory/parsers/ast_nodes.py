"""
Dart Strongly Typed AST Nodes (v1.0.0)
Defines strongly typed syntax tree nodes for Dart 3.x constructs (classes, mixins, extensions, directives, expressions, statements).
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional


@dataclass
class ASTNode:
    """Base class for all Dart Abstract Syntax Tree (AST) nodes."""

    def to_dict(self) -> Dict[str, Any]:
        """Serializes AST node to dictionary."""
        res = {"node_type": self.__class__.__name__}
        for k, v in self.__dict__.items():
            if isinstance(v, ASTNode):
                res[k] = v.to_dict()
            elif isinstance(v, list):
                res[k] = [item.to_dict() if isinstance(item, ASTNode) else item for item in v]
            elif isinstance(v, dict):
                res[k] = {dk: dv.to_dict() if isinstance(dv, ASTNode) else dv for dk, dv in v.items()}
            else:
                res[k] = v
        return res


# -----------------------------------------------------------------------------
# Directives & Top-Level
# -----------------------------------------------------------------------------

@dataclass
class Annotation(ASTNode):
    """Represents a Dart annotation (e.g. `@override`, `@freezed`, `@JsonKey(...)`)."""
    name: str = ""
    arguments: List[str] = field(default_factory=list)


@dataclass
class ImportDirective(ASTNode):
    """Represents an `import 'uri' as prefix show A hide B;` directive."""
    uri: str = ""
    prefix: Optional[str] = None
    show_combinators: List[str] = field(default_factory=list)
    hide_combinators: List[str] = field(default_factory=list)


@dataclass
class ExportDirective(ASTNode):
    """Represents an `export 'uri';` directive."""
    uri: str = ""
    show_combinators: List[str] = field(default_factory=list)
    hide_combinators: List[str] = field(default_factory=list)


@dataclass
class LibraryDirective(ASTNode):
    """Represents a `library library_name;` directive."""
    name: str = ""


@dataclass
class PartDirective(ASTNode):
    """Represents a `part 'file.g.dart';` or `part of 'file.dart';` directive."""
    uri: str = ""
    is_part_of: bool = False


# -----------------------------------------------------------------------------
# Type Representations
# -----------------------------------------------------------------------------

@dataclass
class InterfaceType(ASTNode):
    """Represents a named type reference (e.g. `String`, `Future<List<User>>?`)."""
    name: str = ""
    type_arguments: List[InterfaceType] = field(default_factory=list)
    is_nullable: bool = False


@dataclass
class RecordType(ASTNode):
    """Represents a Dart 3 record type (e.g. `(int x, String y)`)."""
    positional_fields: List[InterfaceType] = field(default_factory=list)
    named_fields: Dict[str, InterfaceType] = field(default_factory=dict)
    is_nullable: bool = False


@dataclass
class GenericParameter(ASTNode):
    """Represents a generic type parameter (e.g. `<T extends State>`)."""
    name: str = ""
    bound: Optional[InterfaceType] = None


# -----------------------------------------------------------------------------
# Declarations
# -----------------------------------------------------------------------------

@dataclass
class ParameterDeclaration(ASTNode):
    """Represents a function or method parameter."""
    name: str = ""
    type_annotation: Optional[InterfaceType] = None
    is_required: bool = False
    is_named: bool = False
    is_positional: bool = True
    default_value: Optional[str] = None
    annotations: List[Annotation] = field(default_factory=list)


@dataclass
class FieldDeclaration(ASTNode):
    """Represents a class field or variable declaration."""
    name: str = ""
    type_annotation: Optional[InterfaceType] = None
    is_final: bool = False
    is_const: bool = False
    is_static: bool = False
    is_late: bool = False
    initializer: Optional[str] = None
    annotations: List[Annotation] = field(default_factory=list)


@dataclass
class VariableDeclaration(ASTNode):
    """Represents a local variable declaration inside a method body."""
    name: str = ""
    type_annotation: Optional[InterfaceType] = None
    is_final: bool = False
    is_const: bool = False
    initializer: Optional[str] = None


@dataclass
class ConstructorDeclaration(ASTNode):
    """Represents a class constructor declaration."""
    name: str = ""
    class_name: str = ""
    parameters: List[ParameterDeclaration] = field(default_factory=list)
    is_factory: bool = False
    is_const: bool = False
    redirect_target: Optional[str] = None
    annotations: List[Annotation] = field(default_factory=list)


@dataclass
class MethodDeclaration(ASTNode):
    """Represents a class method declaration."""
    name: str = ""
    return_type: Optional[InterfaceType] = None
    parameters: List[ParameterDeclaration] = field(default_factory=list)
    generic_parameters: List[GenericParameter] = field(default_factory=list)
    is_static: bool = False
    is_abstract: bool = False
    is_getter: bool = False
    is_setter: bool = False
    is_async: bool = False
    annotations: List[Annotation] = field(default_factory=list)


@dataclass
class FunctionDeclaration(ASTNode):
    """Represents a top-level function declaration."""
    name: str = ""
    return_type: Optional[InterfaceType] = None
    parameters: List[ParameterDeclaration] = field(default_factory=list)
    generic_parameters: List[GenericParameter] = field(default_factory=list)
    is_async: bool = False
    annotations: List[Annotation] = field(default_factory=list)


@dataclass
class ClassDeclaration(ASTNode):
    """Represents a Dart class declaration (abstract, sealed, final, base, interface)."""
    name: str = ""
    is_abstract: bool = False
    is_sealed: bool = False
    is_final: bool = False
    is_base: bool = False
    is_interface: bool = False
    generic_parameters: List[GenericParameter] = field(default_factory=list)
    extends_type: Optional[InterfaceType] = None
    implements_types: List[InterfaceType] = field(default_factory=list)
    mixin_types: List[InterfaceType] = field(default_factory=list)
    fields: List[FieldDeclaration] = field(default_factory=list)
    methods: List[MethodDeclaration] = field(default_factory=list)
    constructors: List[ConstructorDeclaration] = field(default_factory=list)
    annotations: List[Annotation] = field(default_factory=list)


@dataclass
class MixinDeclaration(ASTNode):
    """Represents a `mixin MixinName on BaseClass` declaration."""
    name: str = ""
    on_types: List[InterfaceType] = field(default_factory=list)
    implements_types: List[InterfaceType] = field(default_factory=list)
    fields: List[FieldDeclaration] = field(default_factory=list)
    methods: List[MethodDeclaration] = field(default_factory=list)
    annotations: List[Annotation] = field(default_factory=list)


@dataclass
class ExtensionDeclaration(ASTNode):
    """Represents an `extension ExtName on ExtendedType` declaration."""
    name: Optional[str] = None
    on_type: Optional[InterfaceType] = None
    methods: List[MethodDeclaration] = field(default_factory=list)
    fields: List[FieldDeclaration] = field(default_factory=list)
    annotations: List[Annotation] = field(default_factory=list)


@dataclass
class ExtensionTypeDeclaration(ASTNode):
    """Represents a Dart 3 `extension type ExtType(UnderlyingType val)` declaration."""
    name: str = ""
    underlying_type: Optional[InterfaceType] = None
    methods: List[MethodDeclaration] = field(default_factory=list)
    annotations: List[Annotation] = field(default_factory=list)


@dataclass
class EnumDeclaration(ASTNode):
    """Represents an enum declaration (`enum Status { active, inactive }`)."""
    name: str = ""
    values: List[str] = field(default_factory=list)
    fields: List[FieldDeclaration] = field(default_factory=list)
    methods: List[MethodDeclaration] = field(default_factory=list)
    annotations: List[Annotation] = field(default_factory=list)


@dataclass
class TypedefDeclaration(ASTNode):
    """Represents a type alias declaration (`typedef StringList = List<String>;`)."""
    name: str = ""
    target_type: Optional[InterfaceType] = None
    generic_parameters: List[GenericParameter] = field(default_factory=list)
    annotations: List[Annotation] = field(default_factory=list)


# -----------------------------------------------------------------------------
# Expressions, Statements, & Patterns
# -----------------------------------------------------------------------------

@dataclass
class Expression(ASTNode):
    """Base class for Dart expressions."""
    expression_text: str = ""


@dataclass
class Literal(Expression):
    """Represents literal values (string, integer, double, boolean, null)."""
    value: Any = None
    literal_type: str = "STRING"  # INT, DOUBLE, STRING, BOOL, NULL


@dataclass
class Statement(ASTNode):
    """Base class for Dart statements."""
    statement_text: str = ""


@dataclass
class Pattern(ASTNode):
    """Represents Dart 3 pattern matching expressions (e.g. `var (x, y)`)."""
    pattern_expression: str = ""


@dataclass
class SwitchExpression(Expression):
    """Represents a Dart 3 switch expression (`switch (x) { 1 => 'one', _ => 'other' }`)."""
    target_expression: str = ""
    cases: Dict[str, str] = field(default_factory=dict)


@dataclass
class IfElement(ASTNode):
    """Represents collection control flow if elements (`if (condition) element`)."""
    condition: str = ""
    then_element: str = ""
    else_element: Optional[str] = None


@dataclass
class CollectionElement(ASTNode):
    """Represents collection items, spreads, or control flow elements."""
    element_text: str = ""


@dataclass
class CompilationUnit(ASTNode):
    """Root AST node representing a complete parsed Dart source code file."""

    path: Optional[str] = None
    directives: List[ASTNode] = field(default_factory=list)
    declarations: List[ASTNode] = field(default_factory=list)
    script_tag: Optional[str] = None

    def get_classes(self) -> List[ClassDeclaration]:
        """Returns all class declarations in the file."""
        return [d for d in self.declarations if isinstance(d, ClassDeclaration)]

    def get_imports(self) -> List[ImportDirective]:
        """Returns all import directives in the file."""
        return [d for d in self.directives if isinstance(d, ImportDirective)]
