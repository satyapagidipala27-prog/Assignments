import java.util.Objects;

public class TypeCommand implements Command {
    private final Document document;
    private final String text;

    public TypeCommand(Document document, String text) {
        this.document = Objects.requireNonNull(document, "document");
        this.text = Objects.requireNonNull(text, "text");
    }

    @Override
    public void execute() {
        document.type(text);
    }

    @Override
    public void undo() {
        document.delete(text.length());
    }
}
