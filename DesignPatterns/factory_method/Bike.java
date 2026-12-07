public class Bike implements Vehicle {
    @Override
    public String getName() {
        return "Bike";
    }

    @Override
    public int getNumberOfWheels() {
        return 2;
    }

    @Override
    public String getCapacity() {
        return "2 persons";
    }
}
