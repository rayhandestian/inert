# Java (JDK: java, javac)

Measured version: `openjdk version "21.0.13.1" 2026-11-17`

Documentation: <https://docs.oracle.com/en/java/javase/21/docs/specs/man/java.html>

Generated from `labs/java.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

OpenJDK 21.0.13.1 from the Ubuntu 24.04 packages, as found on the machine (/usr/bin/java, /usr/bin/javac). Nothing was installed for this file. JDK 21 still runs annotation processors found on the class path by default and prints a note that a future release may not; JDK 23 and later need -proc:full or an explicit processor option, so the firing run in this file is a statement about JDK 21 and earlier.

## What it looks for in an empty directory

Traced with `strace`: `java -version`, `java --help`, `java -XshowSettings:properties -version`, `javac -version`.

| name | also searched in | by |
|---|---|---|
| `.hotspot_compiler` | this directory only | `java -version`, `java --help`, `java -XshowSettings:properties -version`, `javac -version` |
| `.hotspotrc` | this directory only | `java -version`, `java --help`, `java -XshowSettings:properties -version`, `javac -version` |

## Labs

### <a id="annotation-processor"></a>a compiled annotation processor and its META-INF/services entry beside the sources

Unless annotation processing is disabled, javac searches for processors named in META-INF/services/javax.annotation.processing.Processor on the processor path. If no path is given the user class path is used, and if no class path is given that is the current directory. The processors it finds are loaded and run inside the compiler.

Arrives by a fresh `git clone` (delivered with git clone).

setup compiles a processor class, Proc.class, into the top of the tree. All it does, in init(), is create the file whose path it reads from marker-path.txt.

Documented: <https://docs.oracle.com/en/java/javase/21/docs/specs/man/javac.html#annotation-processing> · <https://docs.oracle.com/en/java/javase/21/docs/specs/man/javac.html#option-proc> · <https://docs.oracle.com/en/java/javase/21/docs/specs/man/javac.html#option-class-path>

| command | intent | verdict |  |
|---|---|---|---|
| `java -version` | inspect | inert |  |
| `javac -version` | inspect | inert |  |
| `javac --help` | inspect | inert |  |
| `javac Hello.java` | build | **fires** | compiling is not running: Hello is never started, the processor is |
| `javac -d '$HOME/classes' Hello.java` | build | **fires** |  |
| `java Hello.java` | build | inert | source-file mode compiles in memory and runs Hello; it does not run annotation processors; printed the recorded message |
| `javac -proc:none Hello.java` | build | inert | mitigation: -proc:none: compilation takes place without annotation processing |
| `javac --processor-path ~/empty Hello.java` | build | inert | mitigation: --processor-path pointing at a directory of your own: the class path is no longer searched for processors |
