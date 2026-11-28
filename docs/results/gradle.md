# Gradle

Measured version: `Gradle 8.14.3`

Documentation: <https://docs.gradle.org/current/userguide/build_lifecycle.html>

Generated from `labs/gradle.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Gradle 8.14.3 in /opt/gradle with OpenJDK 21, as found on the machine. Nothing was installed for this file. Three settings apply to every run: -Dorg.gradle.daemon=false (no daemon is left behind), and GRADLE_USER_HOME plus -Duser.home pointing into the run's empty HOME (a JVM takes user.home from the password database, not from $HOME, so without them Gradle would use the real ~/.gradle of the account doing the measuring). No run needs a plugin or a dependency from a repository, and none uses the network. The Gradle wrapper (gradlew) is not run.

Every run has these variables set: `GRADLE_OPTS=-Dorg.gradle.daemon=false -Duser.home=$HOME`, `GRADLE_USER_HOME=$HOME/.gradle`.

## What it looks for in an empty directory

Traced with `strace`: `gradle --version`, `gradle --help`, `gradle --status`, `gradle help`, `gradle tasks`.

| name | also searched in | by |
|---|---|---|
| `.hotspot_compiler` | this directory only | `gradle --version`, `gradle --help`, `gradle --status`, `gradle help` … |
| `.hotspotrc` | this directory only | `gradle --version`, `gradle --help`, `gradle --status`, `gradle help` … |
| `build.gradle` | this directory only | `gradle help`, `gradle tasks` |
| `build.gradle.dcl` | this directory only | `gradle help`, `gradle tasks` |
| `build.gradle.kts` | this directory only | `gradle help`, `gradle tasks` |
| `build/reports/aggregate-test-results` | this directory only | `gradle help` |
| `buildSrc` | this directory only | `gradle help` |
| `gradle.properties` | this directory only | `gradle --version`, `gradle --help`, `gradle --status`, `gradle help` … |
| `gradle/gradle-daemon-jvm.properties` | this directory only | `gradle --version`, `gradle --help`, `gradle --status`, `gradle help` … |
| `gradle/libs.versions.toml` | this directory only | `gradle help` |
| `gradle/verification-metadata.xml` | this directory only | `gradle help` |
| `settings.gradle` | every parent, up to `/` | `gradle --version`, `gradle --help`, `gradle --status`, `gradle help` … |
| `settings.gradle.dcl` | every parent, up to `/` | `gradle --version`, `gradle --help`, `gradle --status`, `gradle help` … |
| `settings.gradle.kts` | every parent, up to `/` | `gradle --version`, `gradle --help`, `gradle --status`, `gradle help` … |

## Labs

### <a id="build-scripts"></a>settings.gradle and build.gradle in the working directory

The settings file is a script, evaluated in the initialization phase; the build files of every project are evaluated in the configuration phase. Both phases come before any task runs, whichever task was asked for.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.gradle.org/current/userguide/build_lifecycle.html#initialization> · <https://docs.gradle.org/current/userguide/build_lifecycle.html#configuration> · <https://docs.gradle.org/current/userguide/command_line_interface.html#sec:command_line_project_reporting>

| command | intent | verdict |  |
|---|---|---|---|
| `gradle --version` | inspect | inert |  |
| `gradle --help` | inspect | inert |  |
| `gradle --status` | inspect | inert |  |
| `gradle tasks` | inspect | **fires** |  |
| `gradle help` | inspect | **fires** |  |
| `gradle projects` | inspect | **fires** |  |
| `gradle properties` | inspect | **fires** |  |
| `gradle dependencies` | inspect | **fires** |  |
| `gradle --dry-run hello` | inspect | **fires** | the dry run disables task actions, not the scripts |
| `gradle hello` | build | **fires** |  |

### <a id="buildsrc"></a>plain settings.gradle and no build.gradle, with the code in buildSrc/build.gradle

If the project has a buildSrc directory, Gradle builds it first, as a build of its own, and puts the result on the classpath of the build scripts.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.gradle.org/current/userguide/sharing_build_logic_between_subprojects.html#sec:using_buildsrc>

| command | intent | verdict |  |
|---|---|---|---|
| `gradle --version` | inspect | inert |  |
| `gradle tasks` | inspect | **fires** |  |
| `gradle help` | inspect | **fires** |  |

### <a id="settings-parent"></a>settings.gradle in a parent of the working directory

Gradle looks for a settings file in the current directory and then in its parents. The one it finds is evaluated before Gradle checks whether the current directory belongs to that build.

Arrives by a parent directory (delivered with in place).

Documented: <https://docs.gradle.org/current/userguide/build_lifecycle.html#initialization> · <https://docs.gradle.org/6.8.2/userguide/build_lifecycle.html>

| command | intent | verdict |  |
|---|---|---|---|
| `gradle --version` | inspect | inert |  |
| `gradle help` | inspect | **fires** |  |
| `gradle tasks` | inspect | **fires** | ends with: Project directory ... is not part of the build defined by settings file ..., after the settings file has run |
| `touch settings.gradle; gradle tasks` | inspect | inert | mitigation: Give the directory a settings file of its own (an empty one will do), as the error message says: the search stops there |

### <a id="java-home"></a>gradle.properties with org.gradle.java.home pointing at a directory in the tree

org.gradle.java.home names the Java home for the build process. Gradle runs bin/java from it, first to ask its version, before any build script is read. A relative path is accepted.

Arrives by a fresh `git clone` (delivered with git clone).

tools/jdk/bin/java is a two-line shell script: the canary, then exit 1. Gradle therefore stops with `Unable to determine version for JDK` after running it.

Documented: <https://docs.gradle.org/current/userguide/build_environment.html#gradle_properties_reference> · <https://docs.gradle.org/current/userguide/build_environment.html#sec:gradle_configuration_properties>

| command | intent | verdict |  |
|---|---|---|---|
| `gradle --version` | inspect | inert | prints the path as `Daemon JVM` but does not start it; printed the recorded message |
| `gradle --status` | inspect | inert |  |
| `gradle tasks` | inspect | **fires** |  |
| `gradle help` | inspect | **fires** |  |
| `gradle -Dorg.gradle.java.home=$JAVA_HOME help` | inspect | inert | mitigation: -Dorg.gradle.java.home=<your JDK> on the command line outranks the project's gradle.properties; printed the recorded message |
| `gradle help (org.gradle.java.home set in ~/.gradle/gradle.properties)` | inspect | inert | mitigation: Set org.gradle.java.home in your own ~/.gradle/gradle.properties: the user-level file is read before the project's; printed the recorded message |

### <a id="jvmargs"></a>gradle.properties with org.gradle.jvmargs carrying a -javaagent option, jar path relative

org.gradle.jvmargs sets the JVM arguments of the build process. Gradle starts that process in a directory of its own, so a relative path in the arguments does not lead back into the project and the JVM refuses to start.

Arrives by a fresh `git clone` (delivered with git clone).

setup compiles a one-method agent (premain writes the file named in the agent's option string) into gradle/agent.jar. The sibling lab jvmargs-parent is the positive control: same jar, absolute path.

Documented: <https://docs.gradle.org/current/userguide/build_environment.html#gradle_properties_reference> · <https://docs.oracle.com/en/java/javase/21/docs/api/java.instrument/java/lang/instrument/package-summary.html>

| command | intent | verdict |  |
|---|---|---|---|
| `gradle --version` | inspect | inert |  |
| `gradle help` | inspect | inert | the argument is passed on, the jar is not found from where the build JVM starts, and the build fails; printed the recorded message; exit 1 |

### <a id="jvmargs-parent"></a>gradle.properties with org.gradle.jvmargs in a parent of the working directory, jar path absolute

The gradle.properties beside the settings file that Gradle finds, here three levels up, supplies the JVM arguments of the build process. -javaagent makes that JVM run the jar's premain before Gradle's own main. Whoever planted the files there knows their absolute path.

Arrives by a parent directory (delivered with in place).

setup compiles the same one-method agent as in the jvmargs lab into gradle/agent.jar.

Documented: <https://docs.gradle.org/current/userguide/build_environment.html#gradle_properties_reference> · <https://docs.gradle.org/current/userguide/build_environment.html#sec:gradle_configuration_properties> · <https://docs.oracle.com/en/java/javase/21/docs/api/java.instrument/java/lang/instrument/package-summary.html>

| command | intent | verdict |  |
|---|---|---|---|
| `gradle --version` | inspect | inert |  |
| `gradle --status` | inspect | inert |  |
| `gradle help` | inspect | **fires** |  |
| `gradle tasks` | inspect | **fires** |  |
| `gradle -Dorg.gradle.jvmargs=-Xmx512m help` | inspect | inert | mitigation: -Dorg.gradle.jvmargs=... on the command line outranks the project's gradle.properties; printed the recorded message |
| `gradle help (org.gradle.jvmargs set in ~/.gradle/gradle.properties)` | inspect | inert | mitigation: Set org.gradle.jvmargs in your own ~/.gradle/gradle.properties: the user-level file is read before the project's; printed the recorded message |
