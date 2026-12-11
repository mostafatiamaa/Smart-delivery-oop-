class DeliveryAddress:
    """Stores the destination address of a shipment."""

    def __init__(self, city, street, building_number):
        self.city = city
        self.street = street
        self.building_number = building_number

    def get_full_address(self):
        return f"{self.building_number} {self.street}, {self.city}"


class Shipment:
    """Base class for all shipment types."""

    def __init__(self, tracking_code, description, weight,
                 delivery_fee, destination):
        if not isinstance(tracking_code, str) or not tracking_code.strip():
            raise ValueError("Tracking code cannot be empty.")

        self._tracking_code = tracking_code.strip()
        self.description = description
        self.weight = weight
        self._delivery_fee = 0
        if not self.update_delivery_fee(delivery_fee):
            raise ValueError("Delivery fee must be greater than zero.")
        self.destination = destination

    @property
    def tracking_code(self):
        # Read-only property.
        return self._tracking_code

    @property
    def description(self):
        return self._description

    @description.setter
    def description(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Description cannot be empty.")
        self._description = value.strip()

    @property
    def weight(self):
        return self._weight

    @weight.setter
    def weight(self, value):
        value = float(value)
        if value <= 0:
            raise ValueError("Weight must be greater than zero.")
        self._weight = value

    @property
    def delivery_fee(self):
        # There is no public setter; use update_delivery_fee().
        return self._delivery_fee

    @property
    def estimated_cost(self):
        return self.delivery_fee + (self.weight * 5)

    def update_delivery_fee(self, new_fee):
        new_fee = float(new_fee)
        if new_fee > 0:
            self._delivery_fee = new_fee
            return True
        return False

    def print_shipment(self):
        print("Shipment Type:", self.__class__.__name__)
        print("Tracking Code:", self.tracking_code)
        print("Description:", self.description)
        print(f"Weight: {self.weight:g} KG")
        print(f"Delivery Fee: {self.delivery_fee:g} EGP")
        print("Destination:", self.destination.get_full_address())
        print(f"Estimated Cost: {self.estimated_cost:g} EGP")


class StandardShipment(Shipment):
    """Standard shipment; it uses the base estimated-cost formula."""
    pass


class ExpressShipment(Shipment):
    def __init__(self, tracking_code, description, weight, delivery_fee,
                 destination, extra_fee):
        super().__init__(tracking_code, description, weight,
                         delivery_fee, destination)
        self.extra_fee = extra_fee

    @property
    def extra_fee(self):
        return self._extra_fee

    @extra_fee.setter
    def extra_fee(self, value):
        value = float(value)
        if value < 0:
            raise ValueError("Extra fee must be greater than or equal to zero.")
        self._extra_fee = value

    @property
    def estimated_cost(self):
        return super().estimated_cost + self.extra_fee

    def print_shipment(self):
        super().print_shipment()
        print(f"Extra Fee: {self.extra_fee:g} EGP")


class InternationalShipment(Shipment):
    def __init__(self, tracking_code, description, weight, delivery_fee,
                 destination, destination_country, customs_fee):
        super().__init__(tracking_code, description, weight,
                         delivery_fee, destination)
        self.destination_country = destination_country
        self.customs_fee = customs_fee

    @property
    def destination_country(self):
        return self._destination_country

    @destination_country.setter
    def destination_country(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Destination country cannot be empty.")
        self._destination_country = value.strip()

    @property
    def customs_fee(self):
        return self._customs_fee

    @customs_fee.setter
    def customs_fee(self, value):
        value = float(value)
        if value < 0:
            raise ValueError("Customs fee must be greater than or equal to zero.")
        self._customs_fee = value

    @property
    def estimated_cost(self):
        return super().estimated_cost + self.customs_fee

    def print_shipment(self):
        super().print_shipment()
        print("Destination Country:", self.destination_country)
        print(f"Customs Fee: {self.customs_fee:g} EGP")


class DeliveryCenter:
    """Stores up to 20 shipments in a private list."""

    MAX_SHIPMENTS = 20

    def __init__(self, center_name):
        if not isinstance(center_name, str) or not center_name.strip():
            raise ValueError("Center name cannot be empty.")
        self.center_name = center_name.strip()
        self.__shipments = [None] * self.MAX_SHIPMENTS

    def __getitem__(self, index):
        if isinstance(index, int) and 0 <= index < len(self.__shipments):
            return self.__shipments[index]
        return None

    def __setitem__(self, index, shipment):
        if isinstance(index, int) and 0 <= index < len(self.__shipments):
            self.__shipments[index] = shipment

    def add_shipment(self, shipment):
        for index in range(len(self.__shipments)):
            if self.__shipments[index] is None:
                self.__shipments[index] = shipment
                return True
        return False

    def remove_shipment(self, tracking_code):
        for index in range(len(self.__shipments)):
            shipment = self[index]
            if shipment is not None and shipment.tracking_code == tracking_code:
                # Shift later items left so the stored shipments stay together.
                for next_index in range(index, len(self.__shipments) - 1):
                    self[next_index] = self[next_index + 1]
                self[len(self.__shipments) - 1] = None
                return True
        return False

    def print_all_shipments(self):
        print("\n" + "=" * 45)
        print("Delivery Center:", self.center_name)
        print("=" * 45)

        found_any = False
        for index in range(len(self.__shipments)):
            shipment = self[index]
            if shipment is not None:
                found_any = True
                print()
                shipment.print_shipment()
                print("-" * 45)

        if not found_any:
            print("There are no shipments in this center.")


def read_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be empty. Please try again.")


def read_number(prompt, minimum=None, allow_equal=False):
    while True:
        try:
            value = float(input(prompt))
            if minimum is not None:
                valid = value >= minimum if allow_equal else value > minimum
                if not valid:
                    sign = "greater than or equal to" if allow_equal else "greater than"
                    print(f"Value must be {sign} {minimum}.")
                    continue
            return value
        except ValueError:
            print("Please enter a valid number.")


def read_address():
    city = read_text("City: ")
    street = read_text("Street: ")
    building_number = int(read_number("Building Number: ", 0))
    return DeliveryAddress(city, street, building_number)


def read_common_shipment_data(shipment_type):
    print(f"\nEnter {shipment_type} Data")
    tracking_code = read_text("Tracking Code: ")
    description = read_text("Description: ")
    weight = read_number("Weight (KG): ", 0)
    delivery_fee = read_number("Delivery Fee (EGP): ", 0)
    destination = read_address()
    return tracking_code, description, weight, delivery_fee, destination


def main():
    center_name = read_text("Enter Delivery Center Name: ")
    center = DeliveryCenter(center_name)

    # Create one shipment of each required type.
    common = read_common_shipment_data("Standard Shipment")
    standard = StandardShipment(*common)

    common = read_common_shipment_data("Express Shipment")
    extra_fee = read_number("Extra Fee (EGP): ", 0, allow_equal=True)
    express = ExpressShipment(*common, extra_fee)

    common = read_common_shipment_data("International Shipment")
    country = read_text("Destination Country: ")
    customs_fee = read_number("Customs Fee (EGP): ", 0, allow_equal=True)
    international = InternationalShipment(*common, country, customs_fee)

    for shipment in (standard, express, international):
        if center.add_shipment(shipment):
            print("Shipment Added Successfully.")
        else:
            print("Delivery Center is Full.")

    # Print all shipments.
    center.print_all_shipments()

    # Search using an existing tracking code.
    search_code = read_text("\nEnter a tracking code to search: ")
    found = None
    for index in range(DeliveryCenter.MAX_SHIPMENTS):
        shipment = center[index]
        if shipment is not None and shipment.tracking_code == search_code:
            found = shipment
            break

    if found is not None:
        print("\nShipment Found:")
        found.print_shipment()
    else:
        print("Shipment not found.")

    # Remove one shipment using its tracking code.
    remove_code = read_text("\nEnter a tracking code to remove: ")
    if center.remove_shipment(remove_code):
        print("Shipment Removed Successfully.")
    else:
        print("Shipment not found. Nothing was removed.")

    # Print the shipments that remain.
    print("\nRemaining Shipments:")
    center.print_all_shipments()


if __name__ == "__main__":
    main()
