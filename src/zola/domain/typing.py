from collections.abc import Mapping
from typing import Any, NewType

DataSourceRecord = NewType("DataSourceRecord", Mapping[str, Any])
