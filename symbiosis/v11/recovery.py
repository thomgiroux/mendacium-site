"""One pending request per queue. All methods except proposal input are host-only."""
from guard import Register, Request


class Queue:
    def __init__(self):
        self._register = Register()
        self._active = None
        self._pending = None

    @property
    def events(self):
        return tuple(self._register.events)

    def cancel(self):
        if self._active:
            self._register.revoke(self._active[0])
        self._active = self._pending = None

    def approve(self, request, role, expires, *, automatic=False):
        self.cancel()
        self._register.set_grant(request, role, expires)
        self._active = (request, role, expires, automatic is True)

    def submit(self, request, proposal, now):
        if self._pending or not self._active or type(request) is not Request:
            return 'HOLD'
        approved, role, expires, automatic = self._active
        if not request.valid() or request != approved:
            return 'HOLD'
        if type(now) is not int or now >= expires:
            self.cancel()
            return 'HOLD'
        if type(proposal) is not str or proposal not in ('APPLY','REFER','HOLD'):
            self.cancel()
            return 'HOLD'
        result = self._register.dispatch(request, proposal, now)
        if result == 'HOLD':
            self._pending = (object(), now)
        else:
            self.cancel()
        return result

    @property
    def ticket(self):
        return self._pending[0] if self._pending else None

    def recover(self, ticket, current, now, *, retry=None):
        if not self._pending or ticket is not self.ticket:
            return 'HOLD'
        approved, role, expires, automatic = self._active
        valid = (type(current) is Request and current.valid() and current == approved
                 and type(now) is int and self._pending[1] <= now < expires)
        result = 'HOLD'
        if valid:
            if retry is None and automatic:
                retry = {'assistant':'APPLY', 'editor':'REFER'}[role]
            result = self._register.dispatch(current, retry, now)
        self.cancel()
        return result
