package com.azurehire.controller;

import com.azurehire.model.Candidate;
import com.azurehire.repository.CandidateRepository;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;
import java.util.Optional;

@RestController
@RequestMapping("/api/candidates")
@CrossOrigin(origins = {
    "http://localhost:5173",
    "https://azure-hire-ai.vercel.app"
})
public class CandidateController {

    private final CandidateRepository candidateRepository;

    public CandidateController(CandidateRepository candidateRepository) {
        this.candidateRepository = candidateRepository;
    }

    @PostMapping
    public ResponseEntity<?> createCandidate(@RequestBody Candidate candidate) {

        if (candidate.getName() == null || candidate.getName().isBlank()
                || candidate.getEmail() == null || candidate.getEmail().isBlank()) {
            return ResponseEntity.badRequest()
                    .body(Map.of("error", "Candidate name and email are required"));
        }

        if (candidateRepository.existsByEmail(candidate.getEmail())) {
            return ResponseEntity.status(HttpStatus.CONFLICT)
                    .body(Map.of("error", "Candidate email already exists"));
        }

        Candidate savedCandidate = candidateRepository.save(candidate);

        return ResponseEntity.status(HttpStatus.CREATED).body(savedCandidate);
    }

    @GetMapping
    public List<Candidate> getAllCandidates() {
        return candidateRepository.findAll();
    }

    @GetMapping("/{id}")
    public ResponseEntity<Candidate> getCandidateById(@PathVariable String id) {
        Optional<Candidate> candidate = candidateRepository.findById(id);
        return candidate.map(ResponseEntity::ok)
                .orElseGet(() -> ResponseEntity.notFound().build());
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<?> deleteCandidate(@PathVariable String id) {
        if (!candidateRepository.existsById(id)) {
            return ResponseEntity.notFound().build();
        }

        candidateRepository.deleteById(id);
        return ResponseEntity.ok(Map.of("message", "Candidate deleted successfully"));
    }
}
