# -------- Load Required Libraries --------
library(ggplot2)
library(dplyr)
library(stringr)

# -------- Load Align Percentage Data --------
b1 <- read.csv("", header = TRUE)
b2 <- read.csv("", header = TRUE)

# -------- Add Batch Labels --------
b1$batch <- "batch1"
b2$batch <- "batch2"

# -------- Combine --------
align_data <- rbind(b1, b2)

# -------- Append Batch to Sample Names --------
align_data$sample <- paste0(align_data$sample, "_", align_data$batch)

# -------- Extract Percent from total_map --------
align_data$total_map_pct <- as.numeric(str_extract(align_data$total_map, "(?<=\\().+?(?=%)"))

# -------- Define Sample Order and Conditions --------
sample_names <- c(
  paste0("C4_", 1:4, "_batch2"),   # S
  paste0("D4_", 1:4, "_batch2"),   # G
  paste0("A", 1:7, "_batch1"),     # G
  paste0("B", 1:7, "_batch1")      # S
)

condition <- c(
  rep("S", 4),   # C4
  rep("G", 4),   # D4
  rep("G", 7),   # A
  rep("S", 7)    # B
)

condition_map <- data.frame(sample = sample_names, condition = condition, stringsAsFactors = FALSE)

# -------- Merge Condition Info --------
align_data <- merge(align_data, condition_map, by = "sample")
align_data$condition <- factor(align_data$condition, levels = c("S", "G"))
align_data$batch <- factor(align_data$batch, levels = c("batch1", "batch2"))

# -------- Create Plot --------
p <- ggplot(align_data, aes(x = condition, y = total_map_pct)) +
  geom_boxplot(outlier.shape = NA, alpha = 0.5, size = 1, fill = "gray70") +
  geom_jitter(aes(shape = batch), width = 0.2, size = 0.8, alpha = 0.8, stroke = 1.5) +
  scale_shape_manual(values = c(16, 17)) +
  ylim(0, 100) +  # adjust based on observed values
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

# -------- Save Plot --------
ggsave("", plot = p, width = 1.2, height = 1.8, units = "in", dpi = 300)
