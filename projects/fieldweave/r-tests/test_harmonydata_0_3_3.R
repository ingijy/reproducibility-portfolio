# Integration tests against the actual CRAN harmonydata 0.3.3 package.
# These tests characterize observed behavior; they do not assume the behavior is correct.
suppressPackageStartupMessages(library(harmonydata))
stopifnot(as.character(packageVersion("harmonydata")) == "0.3.3")

make_similarity <- function(values) {
  lapply(seq_len(nrow(values)), function(i) as.list(values[i, ]))
}

# R threshold implementation currently compares raw signed values with >.
a <- create_instrument_from_list(list("A item"), instrument_name = "A")
b <- create_instrument_from_list(list("B item"), instrument_name = "B")
negative_similarity <- make_similarity(matrix(c(1, -0.8, -0.8, 1), nrow = 2, byrow = TRUE))
negative_result <- generate_crosswalk_table(
  list(a, b), negative_similarity, threshold = 0.6,
  is_allow_within_instrument_matches = FALSE,
  is_enforce_one_to_one = FALSE
)
stopifnot(nrow(negative_result) == 0L)

# Exact positive threshold is also excluded by R's strict > condition.
equal_similarity <- make_similarity(matrix(c(1, 0.6, 0.6, 1), nrow = 2, byrow = TRUE))
equal_result <- generate_crosswalk_table(
  list(a, b), equal_similarity, threshold = 0.6,
  is_allow_within_instrument_matches = FALSE,
  is_enforce_one_to_one = FALSE
)
stopifnot(nrow(equal_result) == 0L)

# Positive score above threshold is included.
positive_similarity <- make_similarity(matrix(c(1, 0.8, 0.8, 1), nrow = 2, byrow = TRUE))
positive_result <- generate_crosswalk_table(
  list(a, b), positive_similarity, threshold = 0.6,
  is_allow_within_instrument_matches = FALSE,
  is_enforce_one_to_one = FALSE
)
stopifnot(nrow(positive_result) == 1L)

# With three instruments, the current role-specific used sets permit B to
# appear once as question2 and again as question1 under one-to-one mode.
c <- create_instrument_from_list(list("C item"), instrument_name = "C")
three_similarity <- make_similarity(matrix(c(
  1, 0.95, 0.80,
  0.95, 1, 0.90,
  0.80, 0.90, 1
), nrow = 3, byrow = TRUE))
three_result <- generate_crosswalk_table(
  list(a, b, c), three_similarity, threshold = 0.5,
  is_allow_within_instrument_matches = FALSE,
  is_enforce_one_to_one = TRUE
)
stopifnot(nrow(three_result) == 2L)
all_ids <- c(three_result$question1_id, three_result$question2_id)
stopifnot(any(duplicated(all_ids)))

cat("CRAN harmonydata 0.3.3 runtime characterization passed.\n")
cat("Negative score included:", nrow(negative_result) > 0L, "\n")
cat("Equal threshold included:", nrow(equal_result) > 0L, "\n")
cat("Three-instrument one-to-one rows:", nrow(three_result), "\n")
cat("Repeated endpoint:", any(duplicated(all_ids)), "\n")
print(three_result[, c("question1_id", "question2_id", "match_score")])
