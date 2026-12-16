from typing import TYPE_CHECKING, Any, Literal, Optional, TypeVar, Union

from pydantic import BaseModel as PydanticBaseModel
from pydantic import ConfigDict, SerializationInfo, model_serializer
from typing_extensions import TypeAlias, TypeAliasType

UNSET_SENTINEL = "~?~unset~?~sentinel~?~"


class Unset(PydanticBaseModel):
    @model_serializer(mode="plain")
    def serialize_model(self):
        return UNSET_SENTINEL

    def __bool__(self) -> Literal[False]:
        return False


UNSET = Unset()


class BaseModel(PydanticBaseModel):
    model_config = ConfigDict(
        populate_by_name=True, arbitrary_types_allowed=True, protected_namespaces=()
    )

    @model_serializer(mode="wrap")
    def _omit_absent(self, handler: Any, info: SerializationInfo) -> Any:
        """Leave out fields that were not given.

        A field left ``UNSET`` is dropped. ``None`` is dropped from optional
        fields whose default is ``None``; on a nullable field that defaults to
        ``UNSET``, an explicit ``None`` is kept and sent as ``null``.
        """
        data = handler(self)
        if not isinstance(data, dict):
            return data
        for name, field in type(self).model_fields.items():
            key = (field.serialization_alias or field.alias or name) if info.by_alias else name
            if key not in data:
                continue
            value = data[key]
            if value == UNSET_SENTINEL or (value is None and field.default is None):
                del data[key]
        return data


T = TypeVar("T")
if TYPE_CHECKING:
    Nullable: TypeAlias = Union[T, None]
    OptionalNullable: TypeAlias = Union[Optional[Nullable[T]], Unset]
else:
    Nullable = TypeAliasType("Nullable", Union[T, None], type_params=(T,))
    OptionalNullable = TypeAliasType(
        "OptionalNullable", Union[Optional[Nullable[T]], Unset], type_params=(T,)
    )
