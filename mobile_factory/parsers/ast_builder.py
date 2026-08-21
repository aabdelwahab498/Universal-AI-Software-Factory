"""
Dart ASTBuilder Syntax Parser Engine (v1.0.0)
Transforms a TokenStream into a strongly typed Dart CompilationUnit AST tree.
"""

from __future__ import annotations
from typing import Optional, List
from mobile_factory.parsers.tokens import TokenStream, TokenType
from mobile_factory.parsers.context import ParserContext
from mobile_factory.parsers.diagnostics import ErrorRecovery
from mobile_factory.parsers.symbols import Symbol, SymbolKind
from mobile_factory.parsers.ast_nodes import (
    CompilationUnit, ImportDirective, ExportDirective, ClassDeclaration,
    MixinDeclaration, ExtensionDeclaration, ExtensionTypeDeclaration, EnumDeclaration,
    TypedefDeclaration, MethodDeclaration, FieldDeclaration, ParameterDeclaration,
    InterfaceType, Annotation, GenericParameter
)


class ASTBuilder:
    """Syntax parser engine constructing AST nodes from tokens."""

    def __init__(self, context: ParserContext) -> None:
        self.context = context
        self.stream = context.stream
        self.recovery = ErrorRecovery()

    def parse_compilation_unit(self) -> CompilationUnit:
        """Parses an entire Dart source file token stream into a CompilationUnit AST root."""
        unit = CompilationUnit(path=str(self.context.source_file.path) if self.context.source_file.path else None)

        while not self.stream.is_at_end:
            try:
                # Accumulate annotations (@override, @freezed, @RestApi(...), etc.)
                annotations = self._parse_annotations()

                # Directives (import, export, library, part)
                if self.stream.check(TokenType.KEYWORD_IMPORT):
                    unit.directives.append(self._parse_import_directive())
                elif self.stream.check(TokenType.KEYWORD_EXPORT):
                    unit.directives.append(self._parse_export_directive())

                # Class / Sealed Class / Abstract Class / Mixin / Extension / Enum / Typedef
                elif self._is_class_declaration():
                    class_node = self._parse_class_declaration(annotations)
                    unit.declarations.append(class_node)
                    kind = SymbolKind.SEALED_CLASS if class_node.is_sealed else (SymbolKind.ABSTRACT_CLASS if class_node.is_abstract else SymbolKind.CLASS)
                    self.context.symbol_table.define_global(Symbol(name=class_node.name, kind=kind, ast_node=class_node))

                elif self.stream.check(TokenType.KEYWORD_MIXIN):
                    mixin_node = self._parse_mixin_declaration(annotations)
                    unit.declarations.append(mixin_node)
                    self.context.symbol_table.define_global(Symbol(name=mixin_node.name, kind=SymbolKind.MIXIN, ast_node=mixin_node))

                elif self.stream.check(TokenType.KEYWORD_EXTENSION):
                    if self.stream.peek(1).type == TokenType.KEYWORD_TYPE:
                        ext_type_node = self._parse_extension_type_declaration(annotations)
                        unit.declarations.append(ext_type_node)
                    else:
                        ext_node = self._parse_extension_declaration(annotations)
                        unit.declarations.append(ext_node)

                elif self.stream.check(TokenType.KEYWORD_ENUM):
                    enum_node = self._parse_enum_declaration(annotations)
                    unit.declarations.append(enum_node)
                    self.context.symbol_table.define_global(Symbol(name=enum_node.name, kind=SymbolKind.ENUM, ast_node=enum_node))

                elif self.stream.check(TokenType.KEYWORD_TYPEDEF):
                    typedef_node = self._parse_typedef_declaration(annotations)
                    unit.declarations.append(typedef_node)
                    self.context.symbol_table.define_global(Symbol(name=typedef_node.name, kind=SymbolKind.TYPEDEF, ast_node=typedef_node))

                else:
                    self.stream.advance()

            except Exception as e:
                self.context.diagnostics.add_error(
                    f"Syntax parse error: {e}",
                    self.stream.current.line,
                    self.stream.current.column,
                    self.stream.current.offset
                )
                self.recovery.synchronize(self.stream)

        return unit

    # -------------------------------------------------------------------------
    # Helper & Sub-parsing methods
    # -------------------------------------------------------------------------

    def _parse_annotations(self) -> List[Annotation]:
        annotations: List[Annotation] = []
        while self.stream.check(TokenType.ANNOTATION):
            annot_token = self.stream.advance()
            args: List[str] = []
            if self.stream.match(TokenType.LPAREN):
                depth = 1
                arg_str = ""
                while depth > 0 and not self.stream.is_at_end:
                    if self.stream.check(TokenType.LPAREN):
                        depth += 1
                    elif self.stream.check(TokenType.RPAREN):
                        depth -= 1

                    if depth > 0:
                        arg_str += self.stream.advance().lexeme
                    else:
                        self.stream.advance()  # consume RPAREN
                args.append(arg_str)
            annotations.append(Annotation(name=annot_token.lexeme, arguments=args))
        return annotations

    def _is_class_declaration(self) -> bool:
        c = self.stream.current.type
        if c == TokenType.KEYWORD_CLASS:
            return True
        if c in [TokenType.KEYWORD_ABSTRACT, TokenType.KEYWORD_SEALED, TokenType.KEYWORD_FINAL, TokenType.KEYWORD_BASE, TokenType.KEYWORD_INTERFACE]:
            next_t = self.stream.peek(1).type
            if next_t == TokenType.KEYWORD_CLASS:
                return True
        return False

    def _parse_import_directive(self) -> ImportDirective:
        self.stream.expect(TokenType.KEYWORD_IMPORT)
        uri_token = self.stream.expect(TokenType.LITERAL_STRING)
        prefix = None
        if self.stream.match(TokenType.KEYWORD_AS):
            prefix = self.stream.expect(TokenType.IDENTIFIER).lexeme
        if self.stream.check(TokenType.SEMICOLON):
            self.stream.advance()
        return ImportDirective(uri=uri_token.lexeme, prefix=prefix)

    def _parse_export_directive(self) -> ExportDirective:
        self.stream.expect(TokenType.KEYWORD_EXPORT)
        uri_token = self.stream.expect(TokenType.LITERAL_STRING)
        if self.stream.check(TokenType.SEMICOLON):
            self.stream.advance()
        return ExportDirective(uri=uri_token.lexeme)

    def _parse_class_declaration(self, annotations: List[Annotation]) -> ClassDeclaration:
        is_abstract = False
        is_sealed = False
        is_final = False
        is_base = False
        is_interface = False

        while self.stream.current.type in [
            TokenType.KEYWORD_ABSTRACT, TokenType.KEYWORD_SEALED,
            TokenType.KEYWORD_FINAL, TokenType.KEYWORD_BASE, TokenType.KEYWORD_INTERFACE
        ]:
            t = self.stream.advance().type
            if t == TokenType.KEYWORD_ABSTRACT:
                is_abstract = True
            elif t == TokenType.KEYWORD_SEALED:
                is_sealed = True
            elif t == TokenType.KEYWORD_FINAL:
                is_final = True
            elif t == TokenType.KEYWORD_BASE:
                is_base = True
            elif t == TokenType.KEYWORD_INTERFACE:
                is_interface = True

        self.stream.expect(TokenType.KEYWORD_CLASS)
        name_token = self.stream.expect(TokenType.IDENTIFIER)

        generics = self._parse_generic_parameters()

        extends_type = None
        if self.stream.match(TokenType.KEYWORD_EXTENDS):
            extends_type = self._parse_interface_type()

        implements_types: List[InterfaceType] = []
        if self.stream.match(TokenType.KEYWORD_IMPLEMENTS):
            implements_types = self._parse_interface_type_list()

        mixin_types: List[InterfaceType] = []
        if self.stream.match(TokenType.KEYWORD_WITH):
            mixin_types = self._parse_interface_type_list()

        fields: List[FieldDeclaration] = []
        methods: List[MethodDeclaration] = []

        if self.stream.match(TokenType.LBRACE):
            while not self.stream.check(TokenType.RBRACE) and not self.stream.is_at_end:
                member_annots = self._parse_annotations()
                if self.stream.check(TokenType.KEYWORD_FACTORY) or (self.stream.check(TokenType.KEYWORD_CONST) and self.stream.peek(1).type == TokenType.KEYWORD_FACTORY):
                    self._skip_member_body()
                elif self._is_field_declaration():
                    fields.append(self._parse_field_declaration(member_annots))
                elif self._is_method_declaration():
                    methods.append(self._parse_method_declaration(member_annots))
                else:
                    self._skip_member_body()
            if self.stream.check(TokenType.RBRACE):
                self.stream.advance()

        return ClassDeclaration(
            name=name_token.lexeme,
            is_abstract=is_abstract,
            is_sealed=is_sealed,
            is_final=is_final,
            is_base=is_base,
            is_interface=is_interface,
            generic_parameters=generics,
            extends_type=extends_type,
            implements_types=implements_types,
            mixin_types=mixin_types,
            fields=fields,
            methods=methods,
            annotations=annotations
        )

    def _skip_member_body(self) -> None:
        """Consumes a member signature and body until ; or matching }."""
        while not self.stream.is_at_end:
            if self.stream.check(TokenType.SEMICOLON):
                self.stream.advance()
                return
            elif self.stream.match(TokenType.LBRACE):
                depth = 1
                while depth > 0 and not self.stream.is_at_end:
                    if self.stream.check(TokenType.LBRACE):
                        depth += 1
                    elif self.stream.check(TokenType.RBRACE):
                        depth -= 1
                    self.stream.advance()
                return
            elif self.stream.check(TokenType.RBRACE):
                return
            self.stream.advance()

    def _parse_mixin_declaration(self, annotations: List[Annotation]) -> MixinDeclaration:
        self.stream.expect(TokenType.KEYWORD_MIXIN)
        name = self.stream.expect(TokenType.IDENTIFIER).lexeme
        on_types: List[InterfaceType] = []
        if self.stream.match(TokenType.KEYWORD_ON):
            on_types = self._parse_interface_type_list()

        if self.stream.match(TokenType.LBRACE):
            while not self.stream.check(TokenType.RBRACE) and not self.stream.is_at_end:
                self.stream.advance()
            if self.stream.check(TokenType.RBRACE):
                self.stream.advance()

        return MixinDeclaration(name=name, on_types=on_types, annotations=annotations)

    def _parse_extension_declaration(self, annotations: List[Annotation]) -> ExtensionDeclaration:
        self.stream.expect(TokenType.KEYWORD_EXTENSION)
        name = None
        if self.stream.check(TokenType.IDENTIFIER):
            name = self.stream.advance().lexeme
        on_type = None
        if self.stream.match(TokenType.KEYWORD_ON):
            on_type = self._parse_interface_type()

        if self.stream.match(TokenType.LBRACE):
            while not self.stream.check(TokenType.RBRACE) and not self.stream.is_at_end:
                self.stream.advance()
            if self.stream.check(TokenType.RBRACE):
                self.stream.advance()

        return ExtensionDeclaration(name=name, on_type=on_type, annotations=annotations)

    def _parse_extension_type_declaration(self, annotations: List[Annotation]) -> ExtensionTypeDeclaration:
        self.stream.expect(TokenType.KEYWORD_EXTENSION)
        self.stream.expect(TokenType.KEYWORD_TYPE)
        name = self.stream.expect(TokenType.IDENTIFIER).lexeme
        underlying_type = InterfaceType(name="dynamic")
        if self.stream.match(TokenType.LPAREN):
            underlying_type = self._parse_interface_type()
            if self.stream.check(TokenType.IDENTIFIER):
                self.stream.advance()
            if self.stream.check(TokenType.RPAREN):
                self.stream.advance()

        if self.stream.match(TokenType.LBRACE):
            while not self.stream.check(TokenType.RBRACE) and not self.stream.is_at_end:
                self.stream.advance()
            if self.stream.check(TokenType.RBRACE):
                self.stream.advance()

        return ExtensionTypeDeclaration(name=name, underlying_type=underlying_type, annotations=annotations)

    def _parse_enum_declaration(self, annotations: List[Annotation]) -> EnumDeclaration:
        self.stream.expect(TokenType.KEYWORD_ENUM)
        name = self.stream.expect(TokenType.IDENTIFIER).lexeme
        values: List[str] = []

        if self.stream.match(TokenType.LBRACE):
            while not self.stream.check(TokenType.RBRACE) and not self.stream.is_at_end:
                if self.stream.check(TokenType.IDENTIFIER):
                    values.append(self.stream.advance().lexeme)
                    if self.stream.check(TokenType.COMMA):
                        self.stream.advance()
                else:
                    self.stream.advance()
            if self.stream.check(TokenType.RBRACE):
                self.stream.advance()

        return EnumDeclaration(name=name, values=values, annotations=annotations)

    def _parse_typedef_declaration(self, annotations: List[Annotation]) -> TypedefDeclaration:
        self.stream.expect(TokenType.KEYWORD_TYPEDEF)
        name = self.stream.expect(TokenType.IDENTIFIER).lexeme
        target_type = InterfaceType(name="dynamic")
        if self.stream.match(TokenType.ASSIGN):
            target_type = self._parse_interface_type()
        if self.stream.check(TokenType.SEMICOLON):
            self.stream.advance()
        return TypedefDeclaration(name=name, target_type=target_type, annotations=annotations)

    def _is_field_declaration(self) -> bool:
        t = self.stream.current.type
        if t in [TokenType.KEYWORD_FINAL, TokenType.KEYWORD_CONST, TokenType.KEYWORD_VAR, TokenType.KEYWORD_LATE]:
            if self.stream.peek(1).type == TokenType.KEYWORD_FACTORY:
                return False
            return True
        return False

    def _is_method_declaration(self) -> bool:
        t = self.stream.current.type
        return t in [TokenType.IDENTIFIER, TokenType.KEYWORD_VOID, TokenType.KEYWORD_STATIC]

    def _parse_field_declaration(self, annotations: List[Annotation]) -> FieldDeclaration:
        is_final = False
        is_const = False
        is_static = False
        is_late = False

        while self.stream.current.type in [TokenType.KEYWORD_FINAL, TokenType.KEYWORD_CONST, TokenType.KEYWORD_STATIC, TokenType.KEYWORD_LATE]:
            t = self.stream.advance().type
            if t == TokenType.KEYWORD_FINAL:
                is_final = True
            elif t == TokenType.KEYWORD_CONST:
                is_const = True
            elif t == TokenType.KEYWORD_STATIC:
                is_static = True
            elif t == TokenType.KEYWORD_LATE:
                is_late = True

        if self.stream.check(TokenType.KEYWORD_VAR):
            self.stream.advance()

        type_annot = None
        if self.stream.check(TokenType.IDENTIFIER):
            type_annot = self._parse_interface_type()

        name = self.stream.expect(TokenType.IDENTIFIER).lexeme
        if self.stream.check(TokenType.SEMICOLON):
            self.stream.advance()

        return FieldDeclaration(
            name=name,
            type_annotation=type_annot,
            is_final=is_final,
            is_const=is_const,
            is_static=is_static,
            is_late=is_late,
            annotations=annotations
        )

    def _parse_method_declaration(self, annotations: List[Annotation]) -> MethodDeclaration:
        is_static = False
        if self.stream.match(TokenType.KEYWORD_STATIC):
            is_static = True

        return_type = None
        if self.stream.check(TokenType.IDENTIFIER) and self.stream.peek(1).type in [TokenType.LPAREN, TokenType.DOT]:
            name = self.stream.advance().lexeme
            if self.stream.match(TokenType.DOT):
                name += "." + self.stream.expect(TokenType.IDENTIFIER).lexeme
        else:
            return_type = self._parse_interface_type()
            name = self.stream.expect(TokenType.IDENTIFIER).lexeme

        params: List[ParameterDeclaration] = []
        if self.stream.match(TokenType.LPAREN):
            while not self.stream.check(TokenType.RPAREN) and not self.stream.is_at_end:
                if self.stream.check(TokenType.IDENTIFIER):
                    param_type = self._parse_interface_type()
                    if self.stream.check(TokenType.IDENTIFIER):
                        param_name = self.stream.expect(TokenType.IDENTIFIER).lexeme
                        params.append(ParameterDeclaration(name=param_name, type_annotation=param_type))
                    else:
                        params.append(ParameterDeclaration(name=param_type.name))
                    if self.stream.check(TokenType.COMMA):
                        self.stream.advance()
                else:
                    self.stream.advance()
            if self.stream.check(TokenType.RPAREN):
                self.stream.advance()

        if self.stream.match(TokenType.COLON):
            while not self.stream.check(TokenType.LBRACE) and not self.stream.check(TokenType.SEMICOLON) and not self.stream.is_at_end:
                self.stream.advance()

        if self.stream.match(TokenType.LBRACE):
            depth = 1
            while depth > 0 and not self.stream.is_at_end:
                if self.stream.check(TokenType.LBRACE):
                    depth += 1
                elif self.stream.check(TokenType.RBRACE):
                    depth -= 1
                self.stream.advance()
        elif self.stream.check(TokenType.SEMICOLON):
            self.stream.advance()

        return MethodDeclaration(
            name=name,
            return_type=return_type,
            parameters=params,
            is_static=is_static,
            annotations=annotations
        )

    def _parse_generic_parameters(self) -> List[GenericParameter]:
        generics: List[GenericParameter] = []
        if self.stream.match(TokenType.LT):
            while not self.stream.check(TokenType.GT) and not self.stream.is_at_end:
                if self.stream.check(TokenType.IDENTIFIER):
                    gen_name = self.stream.advance().lexeme
                    bound = None
                    if self.stream.match(TokenType.KEYWORD_EXTENDS):
                        bound = self._parse_interface_type()
                    generics.append(GenericParameter(name=gen_name, bound=bound))
                    if self.stream.check(TokenType.COMMA):
                        self.stream.advance()
                else:
                    self.stream.advance()
            if self.stream.check(TokenType.GT):
                self.stream.advance()
        return generics

    def _parse_interface_type(self) -> InterfaceType:
        if self.stream.check(TokenType.KEYWORD_VOID):
            name = self.stream.advance().lexeme
            return InterfaceType(name=name, type_arguments=[], is_nullable=False)

        name = self.stream.expect(TokenType.IDENTIFIER).lexeme
        type_args: List[InterfaceType] = []
        if self.stream.match(TokenType.LT):
            while not self.stream.check(TokenType.GT) and not self.stream.is_at_end:
                type_args.append(self._parse_interface_type())
                if self.stream.check(TokenType.COMMA):
                    self.stream.advance()
            if self.stream.check(TokenType.GT):
                self.stream.advance()
        is_nullable = self.stream.match(TokenType.QUESTION)
        return InterfaceType(name=name, type_arguments=type_args, is_nullable=is_nullable)

    def _parse_interface_type_list(self) -> List[InterfaceType]:
        types: List[InterfaceType] = []
        types.append(self._parse_interface_type())
        while self.stream.match(TokenType.COMMA):
            types.append(self._parse_interface_type())
        return types
