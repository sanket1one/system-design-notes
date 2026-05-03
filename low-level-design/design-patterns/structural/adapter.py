"""
Adapater:
-> Allows classes with different interfaces to work together

Steps:
1. Interface translation: map method call from one interface to another, handling different signature.
2. No source modification: nor expected interface nor incompatible class.

Type of Adapter:
1. Object Adapter: 
2. Class Adapter


class diagram:
    client --> [<<interface>> Target Interface || method()] <==== [ Adapter | - adaptee: Adaptee | + method()]<#>----- [Adaptee |  ... | + specificMethod() ]

"""

from abc import ABC, abstractmethod
import time

class PaymentProcessor(ABC):
    @abstractmethod
    def process_payment(self, amount: float, currency: str):
        pass

    @abstractmethod
    def is_payment_successful(self) -> bool:
        pass

    @abstractmethod
    def get_transaction_id(self) -> str:
        pass

class InHousePaymentProcessor(PaymentProcessor):
    def __init__(self):
        self._transaction_id = None
        self._payment_successful = False

    def process_payment(self, amount: float, currency: str):
        print(f"InHouseProcessor: Processing {amount} {currency}")
        self._transaction_id = f"TXN_{int(time.time() * 1000)}"
        self._payment_successful = True
        print(f"InHouseProcessor: Success. Txn ID: {self._transaction_id}")

    def is_payment_successful(self) -> bool:
        return self._payment_successful

    def get_transaction_id(self) -> str:
        return self._transaction_id

class CheckoutService:
    def __init__(self, payment_processor: PaymentProcessor):
        self._processor = payment_processor

    def checkout(self, amount: float, currency: str):
        print(f"Checkout: Processing order for ${amount} {currency}")
        self._processor.process_payment(amount, currency)
        if self._processor.is_payment_successful():
            print(f"Checkout: Order successful! Txn: {self._processor.get_transaction_id()}")
        else:
            print("Checkout: Order failed.")

class LegacyGateway:
    def __init__(self):
        self._transaction_reference = None
        self._payment_successful = False

    def execute_transaction(self, total_amount: float, currency: str):
        print(f"LegacyGateway: Executing {currency} {total_amount}")
        self._transaction_reference = time.time_ns()
        self._payment_successful = True
        print(f"LegacyGateway: Done. Ref: {self._transaction_reference}")

    def check_status(self, ref: int) -> bool:
        print(f"LegacyGateway: Checking status for ref: {ref}")
        return self._payment_successful

    def get_reference_number(self) -> int:
        return self._transaction_reference
        
class LegacyGatewayAdapter(PaymentProcessor):
    def __init__(self, legacy_gateway: LegacyGateway):
        self.legacy_gateway = legacy_gateway
        self.current_ref = None
    
    def process_payment(self, amount: float, currency: str):
        print(f"Adapter: Translating processPayment() for {amount} {currency}")
        self.legacy_gateway.execute_transaction(amount, currency)
        self.current_ref = self.legacy_gateway.get_reference_number()
    
    def is_payment_successful(self) -> bool:
        return self.legacy_gateway.check_status(self.current_ref)
    
    def get_transaction_id(self) -> str:
        return str(self.legacy_gateway.get_reference_number())

class EcommerceAppV2:
    @staticmethod
    def main():
        processor = InHousePaymentProcessor()
        modern_checkout = CheckoutService(processor)
        print("--- Using Modern Processor ---")
        modern_checkout.checkout(199.99, "USD")

        print("\n--- Using Legacy Gateway via Adapter ---")

        legacy_gateway = LegacyGateway()
        legacy_adapter = LegacyGatewayAdapter(legacy_gateway)
        checkout_service_legacy = CheckoutService(legacy_adapter)
        checkout_service_legacy.checkout(250.0, "USD")

        print("\n")



print("---------------------------Media Player Example---------------------------")

class MediaPlayer(ABC):
    @abstractmethod
    def play(self, filename: str):
        pass

# Native implementation
class Mp3Player(MediaPlayer):
    def play(self, filename: str):
        print(f"Playing Mp3 file {filename}")

# External codec libraries (Adaptees)
class VlcCodec:
    def play_vlc(self, filename: str):
        print(f"Playing VLC file {filename}")

class Mp4Codec:
    def play_mp4(self, filename: str):
        print(f"Playing MP4 file {filename}")

# Adapter
class VlcPlayerAdapter(MediaPlayer):
    def __init__(self, codec: VlcCodec):
        self._codec = codec

    def play(self, filename: str):
        self.codec.play_vlc(filename)

class Mp4PlayerAdapter(MediaPlayer):
    def __init__(self, codec: Mp4Codec):
        self._codec = codec

    def play(self, filename: str):
        self.codec.play_mp4(filename)

# Client
class AudioPlayer:
    def play_file(self, filename: str):
        extension = filename.split(".", 1)[-1].lower()
        players = {
            "mp3" : lambda: Mp3Player(),
            "vlc" : lambda: VlcPlayerAdapter(VlcCodec()),
            "mp4" : lambda: Mp4PlayerAdapter(Mp4Codec()),
        }

        creator = players.get(extension)

        if not creator:
            print(f"Unsupported format: {extension}")
            return

        creator().play(filename)

player = AudioPlayer()
player.play_file("song.mp3")
player.play_file("movie.mp4")
player.play_file("documentary.vlc")
player.play_file("image.png")


class Thermometer(ABC):
    @abstractmethod
    def get_temperature(self) -> float:
        pass

class CelsiusThermometer(Thermometer):
    def get_temperature(self) -> float:
        return 25.0

class FahrenheitSensor:
    def read_fahrenheit(self) -> float:
        return 98.6

class FahrenheitSensorAdapter(Thermometer):
    def __init__(self, sensor: FahrenheitSensor):
        self._sensor = sensor
    
    def get_temperature(self) -> float:
        return (self._sensor.read_fahrenheit() - 32) * 5/9

celsius = CelsiusThermometer()
print(f"Celsius sensor: {celsius.get_temperature():.1f} C")

# TODO: Uncomment the lines below after implementing the adapter
sensor = FahrenheitSensor()
adapted = FahrenheitSensorAdapter(sensor)
