
package com.azurehire.controller;

import java.util.Map;
import java.util.Locale;

import org.springframework.core.ParameterizedTypeReference;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.http.client.MultipartBodyBuilder;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;
import org.springframework.web.multipart.MultipartFile;

@RestController
@RequestMapping("/api")
@CrossOrigin(origins = {
    "http://localhost:5173",
    "https://azure-hire-ai.vercel.app"
})
public class ApiController {

    private final RestClient aiClient = RestClient.builder()
        .baseUrl(
            System.getenv().getOrDefault(
                "AI_SERVICE_URL",
                "http://localhost:5001"
            )
        )
        .build();

    // Health Check
    @GetMapping("/health")
    public Map<String, String> health() {
        return Map.of(
            "status", "ok",
            "service", "azurehire-backend"
        );
    }

    // AI Assistant
    @PostMapping("/ai/ask")
    public ResponseEntity<Map<String, Object>> ask(
        @RequestBody Map<String, String> body
    ) {
        try {
            Map<String, Object> result = aiClient.post()
                .uri("/ask")
                .contentType(MediaType.APPLICATION_JSON)
                .body(body)
                .retrieve()
                .body(new ParameterizedTypeReference<Map<String, Object>>() {});

            return ResponseEntity.ok(result);

        } catch (RestClientException ex) {
            return ResponseEntity
                .status(HttpStatus.BAD_GATEWAY)
                .body(Map.of(
                    "error", "AI assistant service is unavailable."
                ));
        }
    }

    // Resume PDF Upload and Extraction
    @PostMapping(
        value = "/resumes/upload",
        consumes = MediaType.MULTIPART_FORM_DATA_VALUE
    )
    public ResponseEntity<Map<String, Object>> uploadResume(
        @RequestParam("file") MultipartFile file
    ) {

        if (file.isEmpty()) {
            return ResponseEntity.badRequest().body(
                Map.of("error", "Please upload a PDF file.")
            );
        }

        String filename = file.getOriginalFilename();

        if (filename == null ||
            !filename.toLowerCase(Locale.ROOT).endsWith(".pdf")) {

            return ResponseEntity.badRequest().body(
                Map.of("error", "Only PDF files are supported.")
            );
        }

        try {
            ByteArrayResource resource =
                new ByteArrayResource(file.getBytes()) {
                    @Override
                    public String getFilename() {
                        return filename;
                    }
                };

            MultipartBodyBuilder parts = new MultipartBodyBuilder();

            parts.part("file", resource)
                .filename(filename)
                .contentType(MediaType.APPLICATION_PDF);

            Map<String, Object> result = aiClient.post()
                .uri("/parse-resume")
                .contentType(MediaType.MULTIPART_FORM_DATA)
                .body(parts.build())
                .retrieve()
                .body(new ParameterizedTypeReference<Map<String, Object>>() {});

            return ResponseEntity.ok(result);

        } catch (Exception ex) {
            return ResponseEntity
                .status(HttpStatus.BAD_GATEWAY)
                .body(Map.of(
                    "error", "Resume extraction service is unavailable."
                ));
        }
    }

    // AI Resume Analysis
    @PostMapping("/resumes/analyze")
    public ResponseEntity<Map<String, Object>> analyzeResume(
        @RequestBody Map<String, String> request
    ) {

        String resumeText = request.get("resume_text");

        if (resumeText == null || resumeText.isBlank()) {
            return ResponseEntity.badRequest().body(
                Map.of("error", "Resume text is required.")
            );
        }

        try {
            Map<String, Object> result = aiClient.post()
                .uri("/analyze-resume")
                .contentType(MediaType.APPLICATION_JSON)
                .body(Map.of("resume_text", resumeText))
                .retrieve()
                .body(new ParameterizedTypeReference<Map<String, Object>>() {});

            return ResponseEntity.ok(result);

        } catch (RestClientException ex) {
            return ResponseEntity
                .status(HttpStatus.BAD_GATEWAY)
                .body(Map.of(
                    "error", "AI resume analysis service is unavailable."
                ));
        }
    }
}
