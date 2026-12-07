public class Main {
    public static void main(String[] args) {
        Logger logger = Logger.getInstance();

        logger.info("Application started");
        logger.warning("Low disk space");
        logger.error("Unable to connect to the server");
    }
}
