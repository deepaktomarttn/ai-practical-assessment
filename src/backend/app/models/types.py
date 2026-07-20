from sqlalchemy import Enum as SAEnum


def enum_values(enum_class) -> list[str]:
    return [member.value for member in enum_class]


def enum_column(enum_class, **kwargs):
    return SAEnum(
        enum_class,
        native_enum=False,
        values_callable=enum_values,
        **kwargs,
    )
