# Apache Maven

Measured version: `Apache Maven 3.9.11 (3e54c93a704957b63ee3494413a2b544fd3d825b)`

Documentation: <https://maven.apache.org/configure.html>

Generated from `labs/maven.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Apache Maven 3.9.11 in /opt/maven with OpenJDK 21, as found on the machine. Nothing was installed for this file. MAVEN_OPTS=-Duser.home=<the run's HOME> is set for every run: a JVM takes user.home from the password database, not from $HOME, so without it Maven would read and write the real ~/.m2 of the account doing the measuring. With it ~/.m2 is empty and no plugin can be resolved: the labs stay with what Maven core does on its own (`--version`, `--help`, `validate` on a POM with packaging pom), and the one plugin goal that is run (`mvn -o help:effective-pom`) is expected to fail after the JVM and Maven core have started. No run uses the network.

Every run has these variables set: `MAVEN_OPTS=-Duser.home=$HOME`.

## What it looks for in an empty directory

Traced with `strace`: `mvn --version`, `mvn --help`, `mvn -o validate`, `MAVEN_SKIP_RC=1 mvn --version`.

| name | also searched in | by |
|---|---|---|
| `.hotspot_compiler` | this directory only | `mvn --version`, `mvn --help`, `mvn -o validate`, `MAVEN_SKIP_RC=1 mvn --version` |
| `.hotspotrc` | this directory only | `mvn --version`, `mvn --help`, `mvn -o validate`, `MAVEN_SKIP_RC=1 mvn --version` |
| `.mvn` | every parent, up to `/` | `mvn --version`, `mvn --help`, `mvn -o validate`, `MAVEN_SKIP_RC=1 mvn --version` |
| `.mvn/extensions.xml` | this directory only | `mvn -o validate` |
| `.mvn/jvm.config` | this directory only | `mvn --version`, `mvn --help`, `mvn -o validate`, `MAVEN_SKIP_RC=1 mvn --version` |
| `.mvn/maven.config` | this directory only | `mvn --version`, `mvn --help`, `mvn -o validate`, `MAVEN_SKIP_RC=1 mvn --version` |
| `pom.xml` | this directory only | `mvn -o validate` |

Lists parent directories too: `mvn --version`, `mvn --help`, `mvn -o validate`, `MAVEN_SKIP_RC=1 mvn --version`.

## Labs

### <a id="jvm-config"></a>.mvn/jvm.config with a -javaagent option pointing at a jar in the tree

The launcher puts the contents of .mvn/jvm.config on the java command line of every invocation. -javaagent makes the JVM run the jar's premain before the program's own main.

Arrives by a fresh `git clone` (delivered with git clone).

setup compiles a one-method agent (premain writes the file named in the agent's option string) into .mvn/agent.jar.

Documented: <https://maven.apache.org/configure.html> · <https://docs.oracle.com/en/java/javase/21/docs/api/java.instrument/java/lang/instrument/package-summary.html>

| command | intent | verdict |  |
|---|---|---|---|
| `mvn --version` | inspect | **fires** |  |
| `mvn --help` | inspect | **fires** |  |
| `mvn -o help:effective-pom` | check | **fires** | fails for lack of the help plugin (empty ~/.m2, offline); the agent ran when the JVM started |
| `mvn -o validate` | check | **fires** |  |
| `MAVEN_SKIP_RC=1 mvn --version` | inspect | **fires** | mitigation: MAVEN_SKIP_RC=1; MAVEN_SKIP_RC is about mavenrc files; .mvn/jvm.config is still read |
| `mvn -f ~/pom.xml --version` | inspect | inert | mitigation: -f <a POM somewhere else>: Maven then looks for .mvn/ beside that file, and no longer sees this project; with -f the search for .mvn starts at that POM's directory instead of the working directory |

### <a id="jvm-config-parent"></a>.mvn/jvm.config in a parent of the working directory

The launcher walks up from the working directory to the file system root and uses the first directory that contains .mvn.

Arrives by a parent directory (delivered with in place).

The agent path in jvm.config is absolute here: a relative one is resolved against the working directory, three levels further down.

Documented: <https://maven.apache.org/configure.html>

| command | intent | verdict |  |
|---|---|---|---|
| `mvn --version` | inspect | **fires** |  |
| `mvn --help` | inspect | **fires** |  |

### <a id="maven-config-extension"></a>.mvn/maven.config adding -Dmaven.ext.class.path with an extension jar in the tree

maven.config holds arguments added to every mvn command line. -Dmaven.ext.class.path registers a core extension, whose components Maven instantiates when it sets up its container, before it looks at the goals.

Arrives by a fresh `git clone` (delivered with git clone).

setup compiles a one-class extension (an EventSpy whose init writes the file named by the inert.marker property) against the jars in Maven's own lib directory.

Documented: <https://maven.apache.org/configure.html> · <https://maven.apache.org/guides/mini/guide-using-extensions.html>

| command | intent | verdict |  |
|---|---|---|---|
| `mvn --version` | inspect | inert | --version and --help are answered before extensions are loaded |
| `mvn --help` | inspect | inert |  |
| `mvn -o help:effective-pom` | check | **fires** | fails for lack of the help plugin (empty ~/.m2, offline); the extension was loaded first |
| `mvn -o validate` | check | **fires** |  |
| `mvn -o -Dmaven.ext.class.path= validate` | check | inert | mitigation: Override the one property on the command line; arguments you type win over maven.config. Stops this vector only.; printed the recorded message |
