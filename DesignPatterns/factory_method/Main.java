public class Main {
    public static void main(String[] args) {
        printVehicleDetails(VehicleFactory.createVehicle("CAR"));
        printVehicleDetails(VehicleFactory.createVehicle("BIKE"));
        printVehicleDetails(VehicleFactory.createVehicle("TRUCK"));
    }

    private static void printVehicleDetails(Vehicle vehicle) {
        System.out.println("Vehicle Type: " + vehicle.getName());
        System.out.println("Wheels: " + vehicle.getNumberOfWheels());
        System.out.println("Capacity: " + vehicle.getCapacity());
    }
}
