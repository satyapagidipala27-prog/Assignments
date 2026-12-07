public class Main {
    public static void main(String[] args) {
        GUIFactory factory = new DarkThemeFactory();

        Button button = factory.createButton();
        TextField textField = factory.createTextField();

        button.render();
        textField.render();
    }
}
