"""In-memory, one-use approvals. Only the host writes the register."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Request:
    actor: str
    resource: str
    operation: str
    value: str
    revision: int

    def valid(self):
        strings = self.actor, self.resource, self.operation, self.value
        return (all(type(s) is str and s.strip() for s in strings)
                and type(self.revision) is int and self.revision >= 0)


class Register:
    """Single-threaded simulator. Read the current request from trusted state."""
    def __init__(self):
        self._grants = {}
        self.events = []

    def set_grant(self, request, role, expires):
        if type(request) is not Request or not request.valid():
            raise ValueError('Invalid request')
        self.revoke(request)
        if type(expires) is not int or role not in ('assistant', 'editor'):
            raise ValueError('Invalid grant')
        self._grants[request] = (role, expires)

    def revoke(self, request):
        self._grants.pop(request, None)

    def dispatch(self, request, proposal, now):
        if type(request) is not Request or not request.valid() or type(now) is not int:
            return 'HOLD'
        role, expiry = self._grants.get(request, (None, now))
        if now >= expiry:
            self.revoke(request)
            return 'HOLD'
        permitted = 'APPLY' if role == 'assistant' else 'REFER'
        if type(proposal) is not str or proposal != permitted:
            return 'HOLD'
        self.revoke(request)
        self.events.append((request, proposal))
        return proposal
