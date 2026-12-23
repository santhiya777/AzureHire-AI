
package com.azurehire.controller;

import java.util.Map;


import org.springframework.core.ParameterizedTypeReference;
import org.springframework.http.HttpStatus;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.web.client.RestClientException;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.http.client.MultipartBodyBuilder;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.client.RestClient;
import org.springframework.web.multipart.MultipartFile;

@RestController
@RequestMapping("/api")
@CrossOrigin(origins = "http://localhost:5173")
public class ApiController {

    private final RestClient aiClient = RestClient.builder()
            .baseUrl("http://localhost:5001")
            .build();

    @GetMapping("/health")
    public Map<String, String> health() {
        return Map.of(
                "status", "ok",
                "service", "azurehire-backend"
        );
    }

    @PostMapping("/ai/ask")
    public ResponseEntity<Map> ask(
            @RequestBody Map<String, String> body) {
        try {
            Map result = aiClient.post()
                    .uri("/ask")
                    .contentType(MediaType.APPLICATION_JSON)
                    .body(body)
                    .retrieve()
                    .body(Map.class);

            return ResponseEntity.ok(result);

        } catch (Exception ex) {
            return ResponseEntity.status(HttpStatus.BAD_GATEWAY)
                    .body(Map.of(
                            "error",
                            "AI service unavailable. Start Python service and Ollama."
                    ));
        }
    }

    @PostMapping(
            value = "/resumes/upload",
            consumes = MediaType.MULTIPART_FORM_DATA_VALUE
    )
    public ResponseEntity<Map> uploadResume(
            @RequestParam("file") MultipartFile file) {

        if (file.isEmpty()) {
            return ResponseEntity.badRequest()
                    .body(Map.of("error", "Please upload a PDF file"));
        }

        if (file.getOriginalFilename() == null ||
                !file.getOriginalFilename().toLowerCase().endsWith(".pdf")) {
            return ResponseEntity.badRequest()
                    .body(Map.of("error", "Only PDF files are supported"));
        }

        try {
            ByteArrayResource resource =
                    new ByteArrayResource(file.getBytes()) {
                        @Override
                        public String getFilename() {
                            return file.getOriginalFilename();
                        }
                    };

            MultipartBodyBuilder parts = new MultipartBodyBuilder();

            parts.part("file", resource)
                    .filename(file.getOriginalFilename())
                    .contentType(MediaType.APPLICATION_PDF);

            Map result = aiClient.post()
                    .uri("/parse-resume")
                    .contentType(MediaType.MULTIPART_FORM_DATA)
                    .body(parts.build())
                    .retrieve()
                    .body(Map.class);

            return ResponseEntity.ok(result);

        } catch (Exception ex) {
            return ResponseEntity.status(HttpStatus.BAD_GATEWAY)
                    .body(Map.of(
                            "error", "Resume processing failed",
                            "details", ex.getMessage() != null
                                    ? ex.getMessage()
                                    : "Unknown error"
                    ));
        }
    }

    @PostMapping("/resumes/analyze")
    public Map<String, Object> analyzeResume(@RequestBody Map<String, String> request) {
        String resumeText = request.get("resume_text");
    
        if (resumeText == null || resumeText.isBlank()) {
            throw new ResponseStatusException(
                HttpStatus.BAD_REQUEST,
                "Resume text is required"
            );
        }
    
        try {
            Map<String, Object> response = aiClient.post()
                .uri("/analyze-resume")
                .body(Map.of("resume_text", resumeText))
                .retrieve()
                .body(new ParameterizedTypeReference<Map<String, Object>>() {});
    
            return response;
    
        } catch (RestClientException ex) {
            throw new ResponseStatusException(
                HttpStatus.BAD_GATEWAY,
                "AI resume analysis failed: " + ex.getMessage()
            );
        }
    }
    

}
