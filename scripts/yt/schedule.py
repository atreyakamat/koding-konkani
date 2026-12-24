"""Publish-time slots for scheduled uploads.

Long videos and Shorts each have their own weekly pattern (days + times, in the channel's UTC offset).
Each new upload takes the next free slot after the last one already scheduled (from the ledger), so a
batch uploaded today continues where yesterday's batch stopped. A Short is never scheduled before its
episode's long video. YouTube needs publishAt in the future, so slots start at least minLeadMinutes
from now.
"""

from __future__ import annotations

from datetime import datetime, time, timedelta, timezone

DAY_NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def parse_offset(text: str) -> timezone:
    """'+05:30' -> timezone(+5:30). A fixed offset is enough for India (no daylight saving)."""
    sign = -1 if text.startswith("-") else 1
    hours, minutes = text.lstrip("+-").split(":")
    return timezone(sign * timedelta(hours=int(hours), minutes=int(minutes)))


def parse_local(text: str, tz: timezone) -> datetime:
    """'2027-01-05 18:00' (channel time) -> aware datetime."""
    return datetime.strptime(text.strip(), "%Y-%m-%d %H:%M").replace(tzinfo=tz)


def parse_iso(text: str) -> datetime:
    """RFC 3339 from the API or the ledger, e.g. '2027-01-05T12:30:00Z'."""
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def to_rfc3339(moment: datetime) -> str:
    return moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Pattern:
    """A weekly pattern such as Mon/Wed/Fri at 18:00."""

    def __init__(self, days: list[str], times: list[str], tz: timezone) -> None:
        bad = [d for d in days if d not in DAY_NAMES]
        if bad or not days:
            raise ValueError(f"schedule days must be some of {DAY_NAMES}, got {days}")
        if not times:
            raise ValueError("schedule needs at least one time")
        self.weekdays = sorted({DAY_NAMES.index(d) for d in days})
        self.times = sorted(time.fromisoformat(t) for t in times)
        self.tz = tz

    def next_after(self, moment: datetime) -> datetime:
        """First slot strictly after `moment`."""
        local = moment.astimezone(self.tz)
        day = local.date()
        for _ in range(15):
            if day.weekday() in self.weekdays:
                for t in self.times:
                    slot = datetime.combine(day, t, tzinfo=self.tz)
                    if slot > local:
                        return slot
            day += timedelta(days=1)
        raise RuntimeError("no slot found in two weeks; check the schedule settings")


class Scheduler:
    """Hands out slots for one course, one stream (long or short) at a time."""

    def __init__(
        self,
        patterns: dict[str, Pattern],
        now: datetime,
        lead_minutes: int,
        start_at: datetime | None,
        last_scheduled: dict[str, datetime | None],
    ) -> None:
        self.patterns = patterns
        floor = now + timedelta(minutes=lead_minutes)
        if start_at is not None and start_at > floor:
            # Allow a slot exactly at the start time.
            floor = start_at - timedelta(seconds=1)
        self.cursor: dict[str, datetime] = {}
        for kind in patterns:
            last = last_scheduled.get(kind)
            self.cursor[kind] = max(floor, last) if last else floor

    def take(self, kind: str, not_before: datetime | None = None) -> datetime:
        after = self.cursor[kind]
        if not_before is not None and not_before > after:
            after = not_before
        slot = self.patterns[kind].next_after(after)
        self.cursor[kind] = slot
        return slot
