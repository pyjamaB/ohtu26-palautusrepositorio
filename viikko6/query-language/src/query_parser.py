import re

from matchers import QueryBuilder


_TOKEN = re.compile(
    r"\s*(?:(?P<operator>>=|=|<)|(?P<word>[A-Za-z][A-Za-z0-9_]*)|(?P<number>[0-9]+))"
)
_NUMERIC_FIELDS = {"goals", "assists", "points"}


def _tokenize(query_string):
    tokens = []
    position = 0

    while position < len(query_string):
        match = _TOKEN.match(query_string, position)
        if match is None:
            if query_string[position:].isspace():
                break
            raise ValueError("Invalid query")

        kind = match.lastgroup
        tokens.append((kind, match.group(kind)))
        position = match.end()

    if not tokens:
        raise ValueError("Invalid query")

    return tokens


def _condition_builder(builder, tokens, index):
    if index + 2 >= len(tokens):
        raise ValueError("Invalid query")

    field_kind, field = tokens[index]
    operator_kind, operator = tokens[index + 1]
    value_kind, value = tokens[index + 2]

    if field_kind != "word" or field.lower() in {"and", "or"}:
        raise ValueError("Invalid query")
    if operator_kind != "operator":
        raise ValueError("Invalid query")

    field = field.lower()

    if field == "team":
        if operator != "=" or value_kind != "word" or value.lower() in {"and", "or"}:
            raise ValueError("Invalid query")
        builder = builder.plays_in(value)
    elif field in _NUMERIC_FIELDS:
        if value_kind != "number":
            raise ValueError("Invalid query")
        if operator == ">=":
            builder = builder.has_at_least(int(value), field)
        elif operator == "<":
            builder = builder.has_fewer_than(int(value), field)
        else:
            raise ValueError("Invalid query")
    else:
        raise ValueError("Invalid query")

    return builder


def parse(query_string):
    if not isinstance(query_string, str):
        raise ValueError("Invalid query")

    tokens = _tokenize(query_string)
    branches = []
    branch = QueryBuilder()
    index = 0

    while index < len(tokens):
        branch = _condition_builder(branch, tokens, index)
        index += 3

        if index == len(tokens):
            break

        kind, connector = tokens[index]
        if kind != "word" or connector.lower() not in {"and", "or"}:
            raise ValueError("Invalid query")

        if connector.lower() == "or":
            branches.append(branch)
            branch = QueryBuilder()

        index += 1
        if index == len(tokens):
            raise ValueError("Invalid query")

    branches.append(branch)
    if len(branches) == 1:
        return branches[0].build()

    return QueryBuilder().one_of(*branches).build()
