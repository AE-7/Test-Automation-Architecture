from robot.api.deco import keyword

class CustomLibrary:
    @keyword
    def custom_calculation(self, a, b):
        return int(a) + int(b)