import aiohttp
from icalendar import Calendar

ICS_URL = (
    "https://calendar.google.com/calendar/ical/"
    "en.indian%23holiday%40group.v.calendar.google.com/public/basic.ics"
)


async def fetch_ics(session: aiohttp.ClientSession) -> bytes:
    async with session.get(ICS_URL) as resp:
        return await resp.read()


def parse_holidays(ics_data: bytes, year: int) -> list[dict]:
    cal = Calendar.from_ical(ics_data)

    holidays = []
    for component in cal.walk("VEVENT"):
        dt = component.get("dtstart").dt
        if dt.year != year:
            continue

        holidays.append({
            "date": dt.strftime("%d/%m/%y"),
            "day": dt.strftime("%A").lower(),
            "name": str(component.get("summary")).lower(),
            "notes": str(component.get("description") or "").lower(),
        })

    holidays.sort(key=lambda h: (h["date"][6:8], h["date"][3:5], h["date"][0:2]))
    return holidays


async def get_holidays(year: int) -> list[dict]:
    async with aiohttp.ClientSession() as session:
        ics_data = await fetch_ics(session)
    return parse_holidays(ics_data, year)


if __name__ == "__main__":
    import asyncio
    import json

    async def main():
        holidays = await get_holidays(2026)
        print(json.dumps(holidays, indent=2))

    asyncio.run(main())