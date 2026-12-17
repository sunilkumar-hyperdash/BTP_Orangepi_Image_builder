from typing import List

from common.ip.domain.get_ip import GetIP


class FakeGetIP(GetIP):
    def execute(self) -> List[str]:
        return ['192.168.1.1']
