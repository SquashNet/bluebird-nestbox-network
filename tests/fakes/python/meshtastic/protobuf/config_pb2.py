class Config:
    class PositionConfig:
        class GpsMode:
            DISABLED = 0

    class LoRaConfig:
        class RegionCode:
            US = 1

            @staticmethod
            def Name(number):
                return {0: "UNSET", 1: "US"}[number]
