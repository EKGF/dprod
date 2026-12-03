from dataclasses import dataclass


@dataclass
class Example:
    name: str
    slug: str = ''
    description: str = ''
    text: str = ''
    json: str = ''

