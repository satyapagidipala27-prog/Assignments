public class Truck implements Vehicle {
    @Override
    public String getName() {
        return "Truck";
    }

    @Override
    public int getNumberOfWheels() {
        return 6;
    }

    @Override
    public String getCapacity() {
        return "Cargo";
    }
}
