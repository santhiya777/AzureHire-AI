package com.azurehire.controller;

import com.azurehire.model.Candidate;
import com.azurehire.model.Job;
import com.azurehire.repository.CandidateRepository;
import com.azurehire.repository.JobRepository;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.*;
import java.util.stream.Collectors;

@RestController
@RequestMapping("/api/matching")
@CrossOrigin(origins = {
    "http://localhost:5173",
    "https://azure-hire-ai.vercel.app"
})
public class MatchingController {

    private final CandidateRepository candidateRepository;
    private final JobRepository jobRepository;

    public MatchingController(
            CandidateRepository candidateRepository,
            JobRepository jobRepository) {

        this.candidateRepository = candidateRepository;
        this.jobRepository = jobRepository;
    }

    @GetMapping("/{jobId}")
    public ResponseEntity<?> matchCandidates(@PathVariable String jobId) {

        Optional<Job> jobOptional = jobRepository.findById(jobId);

        if (jobOptional.isEmpty()) {
            return ResponseEntity.notFound().build();
        }

        Job job = jobOptional.get();

        if (job.getRequiredSkills() == null ||
                job.getRequiredSkills().isEmpty()) {
            return ResponseEntity.badRequest()
                    .body(Map.of("error", "Job has no required skills"));
        }

        List<Candidate> candidates = candidateRepository.findAll();

        List<Map<String, Object>> results = new ArrayList<>();

        for (Candidate candidate : candidates) {

            // Collect all candidate information
            StringBuilder profile = new StringBuilder();

            profile.append(candidate.getSkills() == null
                    ? ""
                    : candidate.getSkills());

            profile.append(" ");

            profile.append(candidate.getSummary() == null
                    ? ""
                    : candidate.getSummary());

            // Include project names and descriptions
            if (candidate.getProjects() != null) {
                for (Map<String, Object> project : candidate.getProjects()) {
                    profile.append(" ")
                            .append(project.values());
                }
            }

            // Include work experience
            if (candidate.getWorkExperience() != null) {
                for (Map<String, Object> work :
                        candidate.getWorkExperience()) {
                    profile.append(" ")
                            .append(work.values());
                }
            }

            String candidateProfile = profile.toString()
                    .toLowerCase(Locale.ROOT);

            List<String> matchedSkills = new ArrayList<>();
            List<String> missingSkills = new ArrayList<>();

            // Compare each required skill
            for (String skill : job.getRequiredSkills()) {

                String normalizedSkill = skill.toLowerCase(Locale.ROOT)
                        .trim();

                boolean matched = candidateProfile.contains(normalizedSkill);

                // AI/ML is an explicit indication of Machine Learning
                if (normalizedSkill.equals("machine learning")
                        && candidateProfile.contains("ai/ml")) {
                    matched = true;
                }

                if (matched) {
                    matchedSkills.add(skill);
                } else {
                    missingSkills.add(skill);
                }
            }
// Calculate skill match percentage
double skillScore =
        matchedSkills.size() * 100.0
        / job.getRequiredSkills().size();

// Calculate experience match percentage
double experienceScore = 0;

try {
    double candidateYears =
            Double.parseDouble(candidate.getExperience());

    String required = job.getRequiredExperience();

    double requiredYears = 0;

    if (required != null && !required.isBlank()) {
        String firstNumber = required.split("-")[0].trim();
        requiredYears = Double.parseDouble(firstNumber);
    }

    if (requiredYears <= 0 || candidateYears >= requiredYears) {
        experienceScore = 100;
    } else {
        experienceScore =
                (candidateYears / requiredYears) * 100;
    }

} catch (Exception e) {
    experienceScore = 0;
}

// Combined matching score
double matchScore =
        (skillScore * 0.70) +
        (experienceScore * 0.30);

            Map<String, Object> result = new LinkedHashMap<>();

            result.put("candidateId", candidate.getId());
            result.put("candidateName", candidate.getName());
            result.put("email", candidate.getEmail());
            result.put("matchScore", Math.round(matchScore));
            result.put("skillScore", Math.round(skillScore));
            result.put("experienceScore", Math.round(experienceScore));
            result.put("matchedSkills", matchedSkills);
            result.put("missingSkills", missingSkills);
            result.put("experience", candidate.getExperience());

            results.add(result);
        }

        results.sort((a, b) ->
                Double.compare(
                        ((Number) b.get("matchScore")).doubleValue(),
                        ((Number) a.get("matchScore")).doubleValue()
                )
        );

        return ResponseEntity.ok(results);
    }
}