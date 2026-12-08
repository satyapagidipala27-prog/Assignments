public class Document {
    private StringBuilder content = new StringBuilder();

    public void type(String text) {
        content.append(text);
    }

    public void delete(int length) {
        if (length < 0 || length > content.length()) {
            throw new IllegalArgumentException("Delete length is outside the document");
        }
        content.delete(content.length() - length, content.length());
    }

    public String getContent() {
        return content.toString();
    }
}
