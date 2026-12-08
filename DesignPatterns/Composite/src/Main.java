public class Main {
    public static void main(String[] args) {
        Folder root = new Folder("Root");
        Folder documents = new Folder("Documents");
        Folder projects = new Folder("Projects");
        Folder images = new Folder("Images");
        File resume = new File("Resume.pdf");
        File notes = new File("Notes.txt");
        File javaFile = new File("Main.java");
        File readme = new File("README.txt");
        File photo = new File("photo.jpg");
        documents.add(resume);
        documents.add(notes);
        projects.add(javaFile);
        projects.add(readme);
        images.add(photo);
        documents.add(projects);
        documents.add(images);
        root.add(documents);
        System.out.println("=== File System Hierarchy ===");
        root.display();
        System.out.println("\nTotal files: " + root.countFiles());
    }
}
