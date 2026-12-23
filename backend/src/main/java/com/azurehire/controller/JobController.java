package com.azurehire.controller;

import com.azurehire.model.Job;
import com.azurehire.repository.JobRepository;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/jobs")
@CrossOrigin(origins = {
    "http://localhost:5173",
    "https://azure-hire-ai.vercel.app"
})
public class JobController {

    private final JobRepository jobRepository;

    public JobController(JobRepository jobRepository) {
        this.jobRepository = jobRepository;
    }

    // Create a new job
    @PostMapping
    public ResponseEntity<?> createJob(@RequestBody Job job) {

        if (job.getTitle() == null || job.getTitle().isBlank()) {
            return ResponseEntity.badRequest()
                    .body(Map.of("error", "Job title is required"));
        }

        if (job.getRequiredSkills() == null ||
                job.getRequiredSkills().isEmpty()) {
            return ResponseEntity.badRequest()
                    .body(Map.of("error", "Required skills are needed"));
        }

        Job savedJob = jobRepository.save(job);

        return ResponseEntity.status(HttpStatus.CREATED)
                .body(savedJob);
    }

    // Get all jobs
    @GetMapping
    public List<Job> getAllJobs() {
        return jobRepository.findAll();
    }

    // Get job by ID
    @GetMapping("/{id}")
    public ResponseEntity<Job> getJobById(@PathVariable String id) {

        return jobRepository.findById(id)
                .map(ResponseEntity::ok)
                .orElseGet(() -> ResponseEntity.notFound().build());
    }

    // Delete a job
    @DeleteMapping("/{id}")
    public ResponseEntity<?> deleteJob(@PathVariable String id) {

        if (!jobRepository.existsById(id)) {
            return ResponseEntity.notFound().build();
        }

        jobRepository.deleteById(id);

        return ResponseEntity.ok(
                Map.of("message", "Job deleted successfully")
        );
    }
}