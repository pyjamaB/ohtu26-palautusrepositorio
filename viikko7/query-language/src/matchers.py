class And:
    def __init__(self, *matchers):
        self._matchers = matchers

    def test(self, player):
        for matcher in self._matchers:
            if not matcher.test(player):
                return False

        return True


class PlaysIn:
    def __init__(self, team):
        self._team = team

    def test(self, player):
        return player.team == self._team


class HasAtLeast:
    def __init__(self, value, attr):
        self._value = value
        self._attr = attr

    def test(self, player):
        player_value = getattr(player, self._attr)

        return player_value >= self._value

class All:
    def test(self, player):
        return True

class Not:
    def __init__(self, *matchers):
        self._matchers = matchers
    
    def test(self, player):
        for matcher in self._matchers:
            if not matcher.test(player):
                return True
    
        return False

class HasFewerThan:
    def __init__(self, value, attr):
        self._value = value
        self._attr = attr
    
    def test(self, player):
        player_value = getattr(player, self._attr)
    
        return player_value < self._value

class Or:
    def __init__(self, *matchers):
        self._matchers = matchers

    def test(self, player):
        for matcher in self._matchers:
            if matcher.test(player):
                return True

        return False


class QueryBuilder:
    def __init__(self, build = All):
        self._build = build

    def plays_in(self, team):
        return QueryBuilder(lambda: And(self._build(), PlaysIn(team)))

    def has_at_least(self, value, attr):
        return QueryBuilder(lambda: And(self._build(), HasAtLeast(value, attr)))

    def has_fewer_than(self, value, attr):
        return QueryBuilder(lambda: And(self._build(), HasFewerThan(value, attr)))

    def one_of(self, *matchers):
        return QueryBuilder(lambda: And(self._build(), Or(*(matcher.build() for matcher in matchers))))

    def build(self):
        return self._build()