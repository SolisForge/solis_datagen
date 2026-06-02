# =============================================================================
# Project: SOLIS_DATAGEN
#
# Field representation
#
# Author    Meltwin (github@meltwin.fr)
# Date      10/05/2026 (created 10/05/2026)
# Version   1.0.0
# Copyright Solis Forge | 2026
#           Distributed under MIT License (https://opensource.org/licenses/MIT)
# =============================================================================
from collections.abc import Iterator
from dataclasses import dataclass, field
from logging import Logger
from re import compile
from typing import Any, ClassVar, Generic, TypeVar

from ._common import Context

VARIABLE_EXTRACT = compile(r"\$\{([a-zA-Z][a-zA-Z0-9_]*)\}")
EXEC_EXTRACT = compile(r"\$\((.*)\)")

TEMPORARY_PREFIX = "SOLIS_TEMP_"
""" Prefix for temporary fields names """

_T = TypeVar("_T")


# =============================================================================
class FieldResolveError(Exception):
    """
    Error when resolving a field
    """


# =============================================================================
def to_var(name: str) -> str:
    return f"${{{name}}}"


# =============================================================================
# Fields implementations
# =============================================================================
@dataclass(slots=True)
class FieldInterface(Generic[_T]):
    fmt: _T
    """ Internal text of the field delimiters """
    original: str
    """ Text to use for replacing """
    name: str | None = None

    # ---------------------------------------------------------------
    def resolve(self, context: Context, _globals: dict[str, Any]) -> str:
        """Resolve the value of this field according to the context"""
        ...

    # ---------------------------------------------------------------
    @property
    def template(self) -> str:
        if self.name is None:
            return self.original
        return to_var(self.name)

    # ---------------------------------------------------------------
    def is_runnable(self) -> bool:
        """Return true if this field is executable"""
        ...

    # ---------------------------------------------------------------
    def dump(self) -> str:
        """Format for dumping"""
        return f'{self.template} -> "{self.fmt}"'


# =============================================================================
@dataclass(slots=True)
class ConstantField(FieldInterface[Any]):
    """
    Field that is constant
    """

    # ---------------------------------------------------------------
    def resolve(self, context: Context, _globals: dict[str, Any]) -> str:
        return self.fmt

    # ---------------------------------------------------------------
    def dump(self) -> str:
        """Format for dumping"""
        return f"{self.template} -> CST[{type(self.fmt).__name__}]({self.fmt})"


# =============================================================================
class VariableField(FieldInterface[str]):
    """
    Field that is only a variable
    """

    # ---------------------------------------------------------------
    def resolve(self, context: Context, _globals: dict[str, Any]) -> str:
        return context[self.fmt]

    # ---------------------------------------------------------------
    def dump(self) -> str:
        return f"{self.template} -> ?"


# =============================================================================
@dataclass(slots=True)
class ExecutableField(FieldInterface[str]):
    """
    Field that should be run
    """

    deps: list[str] = field(default_factory=list[str])

    # ---------------------------------------------------------------
    def resolve(self, context: Context, _globals: dict[str, Any]) -> str:
        # Replace variables
        new_text = str(self.fmt)
        for var in self.deps:
            new_text = new_text.replace(to_var(var), f"{context[to_var(var)]}")
        return eval(new_text, _globals)  # type: ignore

    # ---------------------------------------------------------------
    def dump(self) -> str:
        """Format for dumping"""
        return f'{self.template} -> eval("{self.fmt}")'


FIELD_TYPES: list[type] = [ConstantField, VariableField, ExecutableField]


# =============================================================================
# Field set object
# =============================================================================
@dataclass(slots=True)
class FieldsSet:
    """
    Set of fields
    """

    fields: list[FieldInterface[Any]] = field(default_factory=list[FieldInterface[Any]])

    temporary_counter: ClassVar[int] = 0
    """ Counter for temporary fields initialization """

    # -------------------------------------------------------------------------
    # General API
    # -------------------------------------------------------------------------
    def get_parameters(self) -> Iterator[VariableField]:
        """
        Get the parameters of this set (i.e. variables that are not known internally)
        """
        for f in self.fields:
            if isinstance(f, VariableField):
                yield f

    # -------------------------------------------------------------------------
    def get_known_fields(self) -> Iterator[FieldInterface[Any]]:
        """
        Get the known fields from this set (not a parameter)
        """
        for f in self.fields:
            if not isinstance(f, VariableField):
                yield f

    # -------------------------------------------------------------------------
    def get_known_fields_names(self) -> Iterator[str]:
        """
        Get the known fields from this set (not a parameter)
        """
        for f in self.get_known_fields():
            yield f.template

    # -------------------------------------------------------------------------
    def is_complete(self, logger: Logger | None = None) -> bool:
        parameters = list(self.get_parameters())

        # If we should log it
        if logger is not None:
            for param in parameters:
                logger.error(f"Parameter {param.template} is unknown !")
        return len(parameters) == 0

    # -------------------------------------------------------------------------
    def resolve_all(self, context: Context, _globals: dict[str, Any]) -> Context:
        """
        Get the replacement value of all fields in this set according to the context.
        """
        # Split by type
        fields_by_type: dict[type, list[FieldInterface[Any]]] = {
            t: [f for f in self.fields if isinstance(f, t)] for t in FIELD_TYPES
        }

        # Resolve them one by one
        new_context: dict[str, str] = dict(context)
        for t in FIELD_TYPES:
            for f in fields_by_type[t]:
                new_context[f.template] = f.resolve(new_context, _globals)
        return new_context

    # -------------------------------------------------------------------------
    def simplify(self) -> None:
        """
        Remove duplicate fields
        """
        reverse_map: dict[str, FieldInterface[Any]] = {}
        """ Map to get field associated with the template """

        for field in self.fields:
            # Filter out duplicate templates
            if (template := field.template) in reverse_map:
                kept_field = reverse_map[template]
                is_new_a_variable = isinstance(field, VariableField)
                is_old_a_variable = isinstance(kept_field, VariableField)

                # If old value was not a variable and new one is, skip it
                if not is_old_a_variable and is_new_a_variable:
                    continue
                # If old was a variable but not the new one, replace old
                if is_old_a_variable and not is_new_a_variable:
                    reverse_map[template] = field
                    continue
                # If both are parameters, skip it
                if is_new_a_variable and is_old_a_variable:
                    continue

                # If they do not have the same type, raise an error
                if not isinstance(field, type(kept_field)):
                    raise FieldResolveError(
                        f"Two fields of different types ({type(field).__name__}"
                        f" != {type(kept_field).__name__}) have the same "
                        f"template {template}"
                    )

                # If they do not have the same value, raise an error
                if field.fmt != kept_field.fmt:
                    raise FieldResolveError(
                        f"Two field have the same template ({template}) but "
                        f"not the same value ({field.fmt} != {kept_field.fmt})"
                    )
                # Else remove it from the list
                continue

            reverse_map[field.template] = field

        self.fields = list(reverse_map.values())

    # -------------------------------------------------------------------------
    # Field factory
    # -------------------------------------------------------------------------
    def add_constant(self, name: str, value: Any) -> None:
        """
        Add a constant to this set
        """
        self.fields.append(ConstantField(value, value, name))

    # -------------------------------------------------------------------------
    def extend_from_text(self, text: str) -> None:
        """
        Add several fields extracted from a text.
        """
        # Get variables fields
        for var in VARIABLE_EXTRACT.finditer(text):
            self.append_field_from_str_repr(var.group(0))

        # Get executable fields
        for var in EXEC_EXTRACT.finditer(text):
            self.append_field_from_str_repr(var.group(0))

        # Remove duplicates
        self.simplify()

    # -------------------------------------------------------------------------
    def append_any_field(self, obj: Any, name: str) -> None:
        """
        Append a named field of any type
        """
        if not isinstance(obj, str):
            return self.add_constant(name, obj)
        return self.append_field_from_str_repr(obj, name)

    # -------------------------------------------------------------------------
    def append_field_from_str_repr(self, text: str, name: str | None = None) -> None:
        """
        Add a new field from a text representing a field
        """
        # Process variable field
        if (m := VARIABLE_EXTRACT.match(text)) is not None:
            self.fields.append(VariableField(m.group(1), text, name))
            return

        # Process runnable field
        if (m := EXEC_EXTRACT.match(text)) is not None:
            self.__add_exec_from_text(m.group(1), text, name)
            return

        # Else this is a constant field
        if name is None:
            raise FieldResolveError(f"No name given for constant {text}")
        self.fields.append(ConstantField(text, text, name))

    # -------------------------------------------------------------------------
    def __add_exec_from_text(self, match: str, text: str, name: str | None) -> None:
        """
        Add an executable field from its match
        """
        new_text = str(match)
        # Process functions inside functions
        for func in EXEC_EXTRACT.findall(match):
            inner_field_name = self._get_temporary_name()
            self.append_field_from_str_repr(func, inner_field_name)
            new_text = new_text.replace(func, f"${{{inner_field_name}}}")

        self.fields.append(
            ExecutableField(new_text, text, name, VARIABLE_EXTRACT.findall(new_text))
        )

    # -------------------------------------------------------------------------
    @classmethod
    def _get_temporary_name(cls) -> str:
        """Get a name for a unique temporary field"""
        cls.temporary_counter += 1
        return TEMPORARY_PREFIX + str(cls.temporary_counter)

    # -------------------------------------------------------------------------
    # Operators
    # -------------------------------------------------------------------------
    def __add__(self, other: "FieldsSet") -> "FieldsSet":
        new_set = FieldsSet()
        new_set.fields.extend(self.fields)
        new_set.fields.extend(other.fields)
        new_set.simplify()
        return new_set

    # -------------------------------------------------------------------------
    def __str__(self) -> str:
        """Dump the current field set"""
        return "FieldSet{\n\t" + "\n\t".join(f.dump() for f in self.fields) + "\n}"
