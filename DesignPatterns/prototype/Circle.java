class Circle implements Shape {
    int x, y;
    int radius;
    String color;

    Circle(int x, int y, int radius, String color) {
        this.x = x;
        this.y = y;
        this.radius = radius;
        this.color = color;
    }

    @Override
    public Circle clone() {
        return new Circle(x, y, radius, color);
    }

    @Override
    public void draw() {
        System.out.println("(" + x + "," + y + ")" + "," + radius + "," + color);
    }
}