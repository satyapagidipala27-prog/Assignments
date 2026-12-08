import java.util.HashMap;
import java.util.Map;

public class CharacterFactory {
    private final Map<java.lang.Character, ConcreteCharacter> characterMap;

    public CharacterFactory() {
        this.characterMap = new HashMap<>();
    }

    public ConcreteCharacter getCharacter(char symbol) {
        return characterMap.computeIfAbsent(symbol, ConcreteCharacter::new);
    }

    public int getObjectCount() {
        return characterMap.size();
    }
}
