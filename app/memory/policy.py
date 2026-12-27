from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class MemoryPolicy:
    enabled: bool = False
    require_opt_in: bool = True
    store_voice_audio: bool = False

    def may_persist(self, *, opted_in: bool) -> bool:
        return self.enabled and (opted_in or not self.require_opt_in)
