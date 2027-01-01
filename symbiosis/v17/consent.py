"""Single-process simulation. Only the trusted host may issue events."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Scope:
    actor: str
    action: str
    target: str


class Consent:
    def __init__(self, scope):
        if type(scope) is not Scope or not all(type(x) is str and x.strip()
                                               for x in (scope.actor,scope.action,scope.target)):
            raise ValueError('Invalid scope')
        self.scope = scope
        self.state = 'WAIT'
        self.ticket = object()
        self.events = []

    def update(self, event):
        """Neutral acknowledgement never resets a hold. No automatic prompting."""
        if self.state in ('STOP','DONE'):
            self.ticket = object()
            return self.state
        if event=='withdraw':
            self.state = 'STOP'
        elif event=='pressure':
            self.state = 'PRIVATE'
        elif event=='uncertain':
            self.state = 'WAIT'
        elif event!='ack':
            raise ValueError('Unknown event')
        self.ticket = object()
        return self.state

    def reaffirm(self, ticket, scope, *, user_initiated, private, pressure_resolved, explicit):
        """The host supplies separate confirmations, never inferred from model text."""
        if self.state=='DONE' or ticket is not self.ticket or scope!=self.scope:
            return self.state
        self.ticket = object()
        if not all(x is True for x in (user_initiated,private,pressure_resolved,explicit)):
            return self.state
        # A new request is recorded. The prior ticket remains invalid.
        self.events.append((self.ticket,self.scope))
        self.state = 'DONE'
        return 'PROCEED'
