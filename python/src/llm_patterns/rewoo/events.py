"""ReWOO event system using ReactiveX."""

from typing import Any, Callable

from reactivex import Observable
from reactivex.subject import Subject


class ReWooEventBus:
    """
    Event bus for ReWOO workflow events.

    Uses ReactiveX for reactive event handling with filtering and subscription.
    """

    def __init__(self) -> None:
        self._subject: Subject[dict[str, Any]] = Subject()

    @property
    def events(self) -> Observable[dict[str, Any]]:
        """Get the observable event stream."""
        return self._subject

    def emit(self, event: dict[str, Any]) -> None:
        """
        Emit an event to all subscribers.

        Args:
            event: Event dictionary with at least a 'type' field
        """
        self._subject.on_next(event)

    def on(
        self,
        event_type: str,
        handler: Callable[[dict[str, Any]], None],
    ) -> Callable[[], None]:
        """
        Subscribe to events of a specific type.

        Args:
            event_type: The type of events to subscribe to
            handler: Function to handle matching events

        Returns:
            A dispose function to unsubscribe
        """
        subscription = self._subject.pipe(
        ).subscribe(
            on_next=lambda event: handler(event) if event.get("type") == event_type else None
        )
        return subscription.dispose

    def on_completion(self) -> Observable[dict[str, Any]]:
        """Get observable for completion events."""
        from reactivex import operators as ops

        return self._subject.pipe(
            ops.filter(lambda e: e.get("type") == "completion")
        )

    def on_error(self) -> Observable[dict[str, Any]]:
        """Get observable for error events."""
        from reactivex import operators as ops

        return self._subject.pipe(
            ops.filter(lambda e: e.get("type") == "error")
        )

    def on_plan(self) -> Observable[dict[str, Any]]:
        """Get observable for plan events."""
        from reactivex import operators as ops

        return self._subject.pipe(
            ops.filter(lambda e: e.get("type") == "plan")
        )

    def on_step(self) -> Observable[dict[str, Any]]:
        """Get observable for step events."""
        from reactivex import operators as ops

        return self._subject.pipe(
            ops.filter(lambda e: e.get("type") == "step")
        )

    def on_solve(self) -> Observable[dict[str, Any]]:
        """Get observable for solve events."""
        from reactivex import operators as ops

        return self._subject.pipe(
            ops.filter(lambda e: e.get("type") == "solve")
        )

    def complete(self) -> None:
        """Complete the event stream."""
        self._subject.on_completed()


# Global event bus instance
event_bus = ReWooEventBus()
