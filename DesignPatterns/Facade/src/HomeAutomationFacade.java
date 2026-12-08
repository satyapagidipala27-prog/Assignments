public class HomeAutomationFacade {
    private final Lighting lighting;
    private final Heating heating;
    private final Security security;

    public HomeAutomationFacade() {
        lighting = new Lighting();
        heating = new Heating();
        security = new Security();
    }

    public void leaveHome() {
        System.out.println("Leaving Home...");
        lighting.turnOff();
        heating.turnOff();
        security.activate();
    }

    public void arriveHome() {
        System.out.println("Arriving Home...");
        security.deactivate();
        lighting.turnOn();
        heating.turnOn();
    }

    public void turnEverythingOff() {
        lighting.turnOff();
        heating.turnOff();
        security.activate();
    }
}
