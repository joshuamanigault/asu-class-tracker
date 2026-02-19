from bs4 import BeautifulSoup
from playwright.async_api import async_playwright


class ScrapeError(Exception):
    pass


async def get_dynamic_soup(url: str) -> BeautifulSoup:
    """Launch headless Chromium, navigate to the URL, and return parsed HTML.

    Raises ScrapeError if the page doesn't render class results within the timeout.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        try:
            page = await browser.new_page()
            await page.goto(url)
            await page.wait_for_selector("div#class-results", timeout=15000)
            content = await page.content()
            return BeautifulSoup(content, "html.parser")
        except Exception as e:
            raise ScrapeError(f"Failed to load page: {e}") from e
        finally:
            await browser.close()


def extract_class_info(soup: BeautifulSoup, class_name: str) -> list[str]:
    elements = soup.find_all("div", class_=class_name)
    return [element.text.strip() for element in elements]

"""
    Args:
        course_id: ASU class number (e.g. 12345).
        term: Term code in format 2YYX (e.g. 2261 = Spring 2026).

"""
async def parse_classes(course_id: int, term: int) -> list[dict[str, str]]:
    
    url = (
        "https://catalog.apps.asu.edu/catalog/classes/classlist"
        f"?advanced=true"
        f"&campusOrOnlineSelection=A"
        f"&classNbr={course_id}"
        f"&honors=F"
        f"&promod=F"
        f"&searchType=all"
        f"&term={term}"
    )

    soup = await get_dynamic_soup(url)

    subjects = extract_class_info(soup, "course")
    numbers = extract_class_info(soup, "number")
    instructors = extract_class_info(soup, "instructor")
    days = extract_class_info(soup, "days")
    start_times = extract_class_info(soup, "start")
    end_times = extract_class_info(soup, "end")
    locations = extract_class_info(soup, "location")
    dates = extract_class_info(soup, "dates")
    seats = extract_class_info(soup, "seats")
    seats = [seat.replace("\xa0open seats", "") for seat in seats]

    class_sections = []
    for subj, num, instructor, day, start, end, loc, date, seat in zip(
        subjects, numbers, instructors, days,
        start_times, end_times, locations, dates, seats
    ):
        class_sections.append({
            "class_name": subj,
            "class_id": num[:5],
            "instructor": instructor,
            "day": day,
            "start_time": start,
            "end_time": end,
            "location": loc,
            "date": date,
            "seat": seat,
        })

    if class_sections:
        class_sections.pop(0)

    if not class_sections:
        raise ScrapeError(f"No classes found for course_id={course_id}, term={term}")

    return class_sections
