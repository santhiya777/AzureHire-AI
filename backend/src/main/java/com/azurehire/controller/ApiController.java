package com.azurehire.controller;

import java.util.Map;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.client.RestClient;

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

    @GetMapping("/health")
    public Map<String, String> health() {
        return Map.of("status", "ok", "service", "azurehire-backend");
    }

    @PostMapping("/ai/ask")
    public ResponseEntity<Map> ask(@RequestBody Map<String, String> body) {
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
                    .body(Map.of("error", "AI service unavailable. Start the Python service and Ollama."));
        }
    }
}
