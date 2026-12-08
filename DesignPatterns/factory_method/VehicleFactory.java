import java.util.Locale;

public class VehicleFactory {
    public static Vehicle createVehicle(String vehicleType) {
        if (vehicleType == null) {
            throw new IllegalArgumentException("Vehicle type cannot be null");
        }
        switch (vehicleType.trim().toUpperCase(Locale.ROOT)) {
            case "CAR":
                return new Car();
            case "BIKE":
                return new Bike();
            case "TRUCK":
                return new Truck();
            default:
                throw new IllegalArgumentException("Unknown vehicle type: " + vehicleType);
        }
    }
}
