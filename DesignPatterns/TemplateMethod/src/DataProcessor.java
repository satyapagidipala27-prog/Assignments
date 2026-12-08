public abstract class DataProcessor {
    public final void processFile() {
        readFile();
        parseData();
        processData();
        saveResults();
    }

    protected abstract void readFile();

    protected abstract void parseData();

    protected void processData() {
        System.out.println("Processing the data...");
    }

    protected abstract void saveResults();
}
