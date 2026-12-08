class Rectangle implements Shape {
    int x, y;
    int Height;
    int Width;
    String color;

    Rectangle(int x, int y, int Width, int Height, String color) {
        this.x = x;
        this.y = y;
        this.Height = Height;
        this.Width = Width;
        this.color = color;
    }

    @Override
    public Rectangle clone() {
        return new Rectangle(x, y, Width, Height, color);
    }

    @Override
    public void draw() {
        System.out.println("(" + x + "," + y + ")" + "," + Height + "," + Width + "," + color);
    }
}