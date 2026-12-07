public class Car implements Vehicle {
    @Override
    public String getName() {
        return "Car";
    }

    @Override
    public int getNumberOfWheels() {
        return 4;
    }

    @Override
    public String getCapacity() {
        return "4 persons";
    }
}
