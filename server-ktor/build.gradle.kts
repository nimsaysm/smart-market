val ktor_version: String by project
val kotlin_version: String by project
val logback_version: String by project
val exposed_version: String by project
val postgres_version: String by project

plugins {
    kotlin("jvm") version "2.0.0"
    kotlin("plugin.serialization") version "2.0.0"
    id("io.ktor.plugin") version "2.3.12"
}

group = "com.smartmarket"
version = "1.0.0"

application {
    mainClass.set("com.smartmarket.ApplicationKt")
}

repositories {
    mavenCentral()
}

dependencies {
    // ── Ktor server libraries ─────────────────────────────────────────────────
    implementation("io.ktor:ktor-server-core-jvm:$ktor_version")

    implementation("io.ktor:ktor-server-netty-jvm:$ktor_version")

    // Allows Ktor to automatically serialize/deserialize JSON for request and response bodies.
    implementation("io.ktor:ktor-server-content-negotiation-jvm:$ktor_version")

    // The actual JSON implementation (using kotlinx.serialization under the hood).
    implementation("io.ktor:ktor-serialization-kotlinx-json-jvm:$ktor_version")

    // Lets us define what HTTP response to send when an exception is thrown,
    // instead of always returning a 500 with no explanation.
    implementation("io.ktor:ktor-server-status-pages-jvm:$ktor_version")

    // Handles Cross-Origin Resource Sharing. Required if a browser frontend
    // hosted on a different domain calls this API.
    implementation("io.ktor:ktor-server-cors-jvm:$ktor_version")

    // Automatically logs every incoming HTTP request (method, path, status, duration).
    implementation("io.ktor:ktor-server-call-logging-jvm:$ktor_version")

    // ── Ktor client libraries ─────────────────────────────────────────────────
    implementation("io.ktor:ktor-client-core-jvm:$ktor_version")

    // CIO (Coroutine I/O) is an async engine for the client — plays nicely with coroutines.
    implementation("io.ktor:ktor-client-cio-jvm:$ktor_version")

    // Same JSON auto-serialization as the server side, but for client requests/responses.
    implementation("io.ktor:ktor-client-content-negotiation-jvm:$ktor_version")

    // ── Database libraries ────────────────────────────────────────────────────
    // Exposed is JetBrains' ORM (Object-Relational Mapper) for Kotlin.
    // Core DSL for writing queries (SELECT, INSERT, UPDATE, DELETE).
    implementation("org.jetbrains.exposed:exposed-core:$exposed_version")

    // The DAO (Data Access Object) layer — a higher-level ActiveRecord-style API.
    implementation("org.jetbrains.exposed:exposed-dao:$exposed_version")

    // JDBC bridge — connects Exposed to any JDBC-compatible database.
    implementation("org.jetbrains.exposed:exposed-jdbc:$exposed_version")

    // Adds support for date/time column types (datetime, timestamp, etc.).
    implementation("org.jetbrains.exposed:exposed-kotlin-datetime:$exposed_version")

    // The PostgreSQL JDBC driver — the low-level library that speaks the Postgres wire protocol.
    implementation("org.postgresql:postgresql:$postgres_version")

    // ── Logging ───────────────────────────────────────────────────────────────
    implementation("ch.qos.logback:logback-classic:$logback_version")

    // ── Tests ─────────────────────────────────────────────────────────────────

    testImplementation("io.ktor:ktor-server-test-host-jvm:$ktor_version")

    // JUnit test runner integration for Kotlin.
    testImplementation("org.jetbrains.kotlin:kotlin-test-junit:$kotlin_version")
}
