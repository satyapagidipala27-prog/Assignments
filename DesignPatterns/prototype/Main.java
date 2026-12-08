class Main {
    public static void main(String[] args) {
        Circle originalCircle = new Circle(10, 20, 5, "red");
        Rectangle originalRect = new Rectangle(10, 20, 5, 12, "blue");
        Circle circlecopy = originalCircle.clone();
        Rectangle rectanglecopy = originalRect.clone();
        circlecopy.x = 50;
        rectanglecopy.x = 50;
        originalCircle.draw();
        circlecopy.draw();
        originalRect.draw();
        rectanglecopy.draw();
    }
}