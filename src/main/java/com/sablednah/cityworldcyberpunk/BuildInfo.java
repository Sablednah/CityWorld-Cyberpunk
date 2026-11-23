package com.sablednah.cityworldcyberpunk;

import java.io.InputStream;
import java.util.Properties;

/** Which build this is: read from a properties file the build writes, "unknown" when absent, never a failure. */
public final class BuildInfo {

    private BuildInfo() {
    }

    public static String describe() {
        Properties p = new Properties();
        try (InputStream in = BuildInfo.class.getResourceAsStream("/cityworld_cyberpunk/build.properties")) {
            if (in != null)
                p.load(in);
        } catch (Exception e) {
            // unknown is an answer
        }
        return p.getProperty("version", "unknown") + " (build " + p.getProperty("commit", "unknown") + " on "
                + p.getProperty("branch", "unknown") + ", " + p.getProperty("time", "unknown") + ")";
    }
}
