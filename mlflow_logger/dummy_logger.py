__all__ = ["DummyLogger"]


class DummyLogger:
    def __init__(self, *_, **__):
        """Dummy logger used as placeholder."""
        ...

    def __getattr__(self, attr):
        return _DummyDispatcher(self, attr)


class _DummyDispatcher:
    def __init__(self, caller, name):
        self.caller = caller
        self.name = name

    def __call__(self, *_, **__):
        setattr(self.caller, self.name, self.mock)
        return getattr(self.caller, self.name)(*_, **__)

    @classmethod
    def mock(cls, *_, **__):
        pass