# Load libraries
library(ggplot2)

# -------- Load QA Data --------
qa_b1 <- read.csv(" ", header = TRUE)
qa_b2 <- read.csv(" ", header = TRUE)

# -------- Align Column Order --------
qa_b2 <- qa_b2[, names(qa_b1)]  # Match column order to batch 1

# -------- Combine QA Data --------
qa_combined <- rbind(qa_b1, qa_b2)

# -------- Add Batch Labels --------
qa_combined$batch <- c(rep("batch1", nrow(qa_b1)), rep("batch2", nrow(qa_b2)))

# -------- Append Batch to Sample Names --------
qa_combined$sample <- paste0(qa_combined$sample, "_", qa_combined$batch)

# -------- Define Sample Order and Conditions --------
sample_names <- c(
  paste0("C4_", 1:4, "_batch2"),   # S
  paste0("D4_", 1:4, "_batch2"),   # G
  paste0("A", 1:7, "_batch1"),     # G
  paste0("B", 1:7, "_batch1")      # S
)

condition <- c(
  rep("S", 4),   # C4_1 to C4_4
  rep("G", 4),   # D4_1 to D4_4
  rep("G", 7),   # A1 to A7
  rep("S", 7)    # B1 to B7
)

# -------- Create and Merge Condition Map --------
condition_map <- data.frame(sample = sample_names, condition = condition, stringsAsFactors = FALSE)
qa_combined <- merge(qa_combined, condition_map, by = "sample")

# -------- Convert to Factors --------
qa_combined$condition <- factor(qa_combined$condition, levels = c("S", "G"))
qa_combined$batch <- factor(qa_combined$batch, levels = c("batch1", "batch2"))

p <- ggplot(qa_combined, aes(x = condition, y = Q30)) +
  geom_boxplot(outlier.shape = NA, alpha = 0.5, size = 1, fill = "gray70") +
  geom_jitter(aes(shape = batch), width = 0.2, size = 0.8, alpha = 0.8, stroke = 1.5) +
  scale_shape_manual(values = c(16, 17)) +
  ylim(80, 100) +
  labs(x = NULL, y = NULL) +
  theme_minimal(base_size = 10) +
  theme(
    panel.background = element_blank(),
    panel.grid.major = element_blank(),
    panel.grid.minor = element_blank(),
    axis.line.y.left = element_line(color = "black", size = 2),
    axis.line.x.bottom = element_blank(),
    axis.ticks.y.left = element_line(size = 2),
    axis.ticks.x.bottom = element_line(size = 2),
    axis.text.x = element_text(angle = 45, hjust = 1, size = 8),
    axis.text.y = element_text(size = 8),
    axis.title = element_blank(),
    legend.position = "none",
    plot.title = element_blank()
  )

ggsave(" ", plot = p, width = 1.2, height = 1.8, units = "in", dpi = 300)
