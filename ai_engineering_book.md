# AI Engineering: Building Applications with Foundation Models

Index of the book *AI Engineering* by Chip Huyen (O'Reilly), reproduced from memory as a reading map. Chapter and section titles may differ slightly from the printed edition; check the book for the exact wording.

## Preface

## 1. Introduction to Building AI Applications with Foundation Models

- [The Rise of AI Engineering](ai_engineering_book/ch01/ch01_1_the_rise_of_ai_engineering.md)
  - [From Language Models to Large Language Models](ai_engineering_book/ch01/ch01_2_from_language_models_to_large_language_models.md)
  - [From Large Language Models to Foundation Models](ai_engineering_book/ch01/ch01_3_from_large_language_models_to_foundation_models.md)
  - [From Foundation Models to AI Engineering](ai_engineering_book/ch01/ch01_4_from_foundation_models_to_ai_engineering.md)
- [Foundation Model Use Cases](ai_engineering_book/ch01/ch01_5_foundation_model_use_cases.md)
  - [Coding](ai_engineering_book/ch01/ch01_5_1_coding.md)
  - [Image and Video Production](ai_engineering_book/ch01/ch01_5_2_image_and_video_production.md)
  - [Writing](ai_engineering_book/ch01/ch01_5_3_writing.md)
  - [Education](ai_engineering_book/ch01/ch01_5_4_education.md)
  - [Conversational Bots](ai_engineering_book/ch01/ch01_5_5_conversational_bots.md)
  - [Information Aggregation](ai_engineering_book/ch01/ch01_5_6_information_aggregation.md)
  - [Data Organization](ai_engineering_book/ch01/ch01_5_7_data_organization.md)
  - [Workflow Automation](ai_engineering_book/ch01/ch01_5_8_workflow_automation.md)
- [Planning AI Applications](ai_engineering_book/ch01/ch01_6_planning_ai_applications.md)
  - [Use Case Evaluation](ai_engineering_book/ch01/ch01_6_1_use_case_evaluation.md)
  - [Setting Expectations](ai_engineering_book/ch01/ch01_6_2_setting_expectations.md)
  - [Milestone Planning](ai_engineering_book/ch01/ch01_6_3_milestone_planning.md)
  - [Maintenance](ai_engineering_book/ch01/ch01_6_4_maintenance.md)
- [The AI Engineering Stack](ai_engineering_book/ch01/ch01_7_the_ai_engineering_stack.md)
  - [Three Layers of the AI Stack](ai_engineering_book/ch01/ch01_7_1_three_layers_of_the_ai_stack.md)
  - [AI Engineering Versus ML Engineering](ai_engineering_book/ch01/ch01_7_2_ai_engineering_versus_ml_engineering.md)
  - [AI Engineering Versus Full-Stack Engineering](ai_engineering_book/ch01/ch01_7_3_ai_engineering_versus_full_stack_engineering.md)
- [Summary](ai_engineering_book/ch01/ch01_8_summary.md)

## 2. Understanding Foundation Models

- [Training Data](ai_engineering_book/ch02/ch02_1_training_data.md)
  - [Multilingual Models](ai_engineering_book/ch02/ch02_1_1_multilingual_models.md)
  - [Domain-Specific Models](ai_engineering_book/ch02/ch02_1_2_domain_specific_models.md)
- [Modeling](ai_engineering_book/ch02/ch02_2_modeling.md)
  - [Model Architecture](ai_engineering_book/ch02/ch02_2_1_model_architecture.md)
  - [Model Size](ai_engineering_book/ch02/ch02_2_2_model_size.md)
- [Post-Training](ai_engineering_book/ch02/ch02_3_post_training.md)
  - [Supervised Finetuning](ai_engineering_book/ch02/ch02_3_1_supervised_finetuning.md)
  - [Preference Finetuning](ai_engineering_book/ch02/ch02_3_2_preference_finetuning.md)
- [Sampling](ai_engineering_book/ch02/ch02_4_sampling.md)
  - [Sampling Fundamentals](ai_engineering_book/ch02/ch02_4_1_sampling_fundamentals.md)
  - [Sampling Strategies](ai_engineering_book/ch02/ch02_4_2_sampling_strategies.md)
  - [Test Time Compute](ai_engineering_book/ch02/ch02_4_3_test_time_compute.md)
  - [Structured Outputs](ai_engineering_book/ch02/ch02_4_4_structured_outputs.md)
  - [The Probabilistic Nature of AI](ai_engineering_book/ch02/ch02_4_5_the_probabilistic_nature_of_ai.md)
- [Summary](ai_engineering_book/ch02/ch02_5_summary.md)

## 3. Evaluation Methodology

- [Challenges of Evaluating Foundation Models](ai_engineering_book/ch03/ch03_1_challenges_of_evaluating_foundation_models.md)
- [Understanding Language Modeling Metrics](ai_engineering_book/ch03/ch03_2_understanding_language_modeling_metrics.md)
  - [Entropy](ai_engineering_book/ch03/ch03_2_1_entropy.md)
  - [Cross Entropy](ai_engineering_book/ch03/ch03_2_2_cross_entropy.md)
  - [Bits-per-Character and Bits-per-Byte](ai_engineering_book/ch03/ch03_2_3_bits_per_character_and_bits_per_byte.md)
  - [Perplexity](ai_engineering_book/ch03/ch03_2_4_perplexity.md)
  - [Perplexity Interpretation and Use Cases](ai_engineering_book/ch03/ch03_2_5_perplexity_interpretation_and_use_cases.md)
- [Exact Evaluation](ai_engineering_book/ch03/ch03_3_exact_evaluation.md)
  - [Functional Correctness](ai_engineering_book/ch03/ch03_3_1_functional_correctness.md)
  - [Similarity Measurements Against Reference Data](ai_engineering_book/ch03/ch03_3_2_similarity_measurements_against_reference_data.md)
  - [Introduction to Embedding](ai_engineering_book/ch03/ch03_3_3_introduction_to_embedding.md)
- [AI as a Judge](ai_engineering_book/ch03/ch03_4_ai_as_a_judge.md)
  - [Why AI as a Judge?](ai_engineering_book/ch03/ch03_4_1_why_ai_as_a_judge.md)
  - [How to Use AI as a Judge](ai_engineering_book/ch03/ch03_4_2_how_to_use_ai_as_a_judge.md)
  - [Limitations of AI as a Judge](ai_engineering_book/ch03/ch03_4_3_limitations_of_ai_as_a_judge.md)
  - [What Models Can Act as Judges?](ai_engineering_book/ch03/ch03_4_4_what_models_can_act_as_judges.md)
- [Ranking Models with Comparative Evaluation](ai_engineering_book/ch03/ch03_5_ranking_models_with_comparative_evaluation.md)
  - [Challenges of Comparative Evaluation](ai_engineering_book/ch03/ch03_5_1_challenges_of_comparative_evaluation.md)
  - [The Future of Comparative Evaluation](ai_engineering_book/ch03/ch03_5_2_the_future_of_comparative_evaluation.md)
- [Summary](ai_engineering_book/ch03/ch03_6_summary.md)

## 4. Evaluate AI Systems

- [Evaluation Criteria](ai_engineering_book/ch04/ch04_1_evaluation_criteria.md)
  - [Domain-Specific Capability](ai_engineering_book/ch04/ch04_1_1_domain_specific_capability.md)
  - [Generation Capability](ai_engineering_book/ch04/ch04_1_2_generation_capability.md)
  - [Instruction-Following Capability](ai_engineering_book/ch04/ch04_1_3_instruction_following_capability.md)
  - [Cost and Latency](ai_engineering_book/ch04/ch04_1_4_cost_and_latency.md)
- [Model Selection](ai_engineering_book/ch04/ch04_2_model_selection.md)
  - [Model Selection Workflow](ai_engineering_book/ch04/ch04_2_1_model_selection_workflow.md)
  - [Model Build Versus Buy](ai_engineering_book/ch04/ch04_2_2_model_build_versus_buy.md)
  - [Navigating Public Benchmarks](ai_engineering_book/ch04/ch04_2_3_navigating_public_benchmarks.md)
- [Design Your Evaluation Pipeline](ai_engineering_book/ch04/ch04_3_design_your_evaluation_pipeline.md)
  - [Step 1. Evaluate All Components in a System](ai_engineering_book/ch04/ch04_3_1_step_1_evaluate_all_components_in_a_system.md)
  - [Step 2. Create an Evaluation Guideline](ai_engineering_book/ch04/ch04_3_2_step_2_create_an_evaluation_guideline.md)
  - [Step 3. Define Evaluation Methods and Data](ai_engineering_book/ch04/ch04_3_3_step_3_define_evaluation_methods_and_data.md)
- [Summary](ai_engineering_book/ch04/ch04_4_summary.md)

## 5. Prompt Engineering

- [Introduction to Prompting](ai_engineering_book/ch05/ch05_1_introduction_to_prompting.md)
  - [Prompt Structure](ai_engineering_book/ch05/ch05_1_1_prompt_structure.md)
  - [In-Context Learning: Zero-Shot and Few-Shot](ai_engineering_book/ch05/ch05_1_2_in_context_learning_zero_shot_and_few_shot.md)
  - [System Prompt and User Prompt](ai_engineering_book/ch05/ch05_1_3_system_prompt_and_user_prompt.md)
  - [Context Length and Context Efficiency](ai_engineering_book/ch05/ch05_1_4_context_length_and_context_efficiency.md)
- [Prompt Engineering Best Practices](ai_engineering_book/ch05/ch05_2_prompt_engineering_best_practices.md)
  - [Write Clear and Explicit Instructions](ai_engineering_book/ch05/ch05_2_1_write_clear_and_explicit_instructions.md)
  - [Provide Sufficient Context](ai_engineering_book/ch05/ch05_2_2_provide_sufficient_context.md)
  - [Break Complex Tasks into Simpler Subtasks](ai_engineering_book/ch05/ch05_2_3_break_complex_tasks_into_simpler_subtasks.md)
  - [Give the Model Time to Think](ai_engineering_book/ch05/ch05_2_4_give_the_model_time_to_think.md)
  - [Iterate on Your Prompts](ai_engineering_book/ch05/ch05_2_5_iterate_on_your_prompts.md)
  - [Evaluate Prompt Engineering Tools](ai_engineering_book/ch05/ch05_2_6_evaluate_prompt_engineering_tools.md)
  - [Organize and Version Prompts](ai_engineering_book/ch05/ch05_2_7_organize_and_version_prompts.md)
- [Defensive Prompt Engineering](ai_engineering_book/ch05/ch05_3_defensive_prompt_engineering.md)
  - [Proprietary Prompts and Reverse Prompt Engineering](ai_engineering_book/ch05/ch05_3_1_proprietary_prompts_and_reverse_prompt_engineering.md)
  - [Jailbreaking and Prompt Injection](ai_engineering_book/ch05/ch05_3_2_jailbreaking_and_prompt_injection.md)
  - [Information Extraction](ai_engineering_book/ch05/ch05_3_3_information_extraction.md)
  - [Defenses Against Prompt Attacks](ai_engineering_book/ch05/ch05_3_4_defenses_against_prompt_attacks.md)
- [Summary](ai_engineering_book/ch05/ch05_4_summary.md)

## 6. RAG and Agents

- [RAG](ai_engineering_book/ch06/ch06_1_rag.md)
  - [RAG Architecture](ai_engineering_book/ch06/ch06_1_1_rag_architecture.md)
  - [Retrieval Algorithms](ai_engineering_book/ch06/ch06_1_2_retrieval_algorithms.md)
  - [Retrieval Optimization](ai_engineering_book/ch06/ch06_1_3_retrieval_optimization.md)
  - [RAG Beyond Texts](ai_engineering_book/ch06/ch06_1_4_rag_beyond_texts.md)
- [Agents](ai_engineering_book/ch06/ch06_2_agents.md)
  - [Agent Overview](ai_engineering_book/ch06/ch06_2_1_agent_overview.md)
  - [Tools](ai_engineering_book/ch06/ch06_2_2_tools.md)
  - [Planning](ai_engineering_book/ch06/ch06_2_3_planning.md)
  - [Agent Failure Modes and Evaluation](ai_engineering_book/ch06/ch06_2_4_agent_failure_modes_and_evaluation.md)
- [Memory](ai_engineering_book/ch06/ch06_3_memory.md)
- [Summary](ai_engineering_book/ch06/ch06_4_summary.md)

## 7. Finetuning

- [Finetuning Overview](ai_engineering_book/ch07/ch07_1_finetuning_overview.md)
- [When to Finetune](ai_engineering_book/ch07/ch07_2_when_to_finetune.md)
  - [Reasons to Finetune](ai_engineering_book/ch07/ch07_2_1_reasons_to_finetune.md)
  - [Reasons Not to Finetune](ai_engineering_book/ch07/ch07_2_2_reasons_not_to_finetune.md)
  - [Finetuning and RAG](ai_engineering_book/ch07/ch07_2_3_finetuning_and_rag.md)
- [Memory Bottlenecks](ai_engineering_book/ch07/ch07_3_memory_bottlenecks.md)
  - [Backpropagation and Trainable Parameters](ai_engineering_book/ch07/ch07_3_1_backpropagation_and_trainable_parameters.md)
  - [Memory Math](ai_engineering_book/ch07/ch07_3_2_memory_math.md)
  - [Numerical Representations](ai_engineering_book/ch07/ch07_3_3_numerical_representations.md)
  - [Quantization](ai_engineering_book/ch07/ch07_3_4_quantization.md)
- [Finetuning Techniques](ai_engineering_book/ch07/ch07_4_finetuning_techniques.md)
  - [Parameter-Efficient Finetuning](ai_engineering_book/ch07/ch07_4_1_parameter_efficient_finetuning.md)
  - [Model Merging and Multi-Task Finetuning](ai_engineering_book/ch07/ch07_4_2_model_merging_and_multi_task_finetuning.md)
  - [Finetuning Tactics](ai_engineering_book/ch07/ch07_4_3_finetuning_tactics.md)
- [Summary](ai_engineering_book/ch07/ch07_5_summary.md)

## 8. Dataset Engineering

- [Data Curation](ai_engineering_book/ch08/ch08_1_data_curation.md)
  - [Data Quality](ai_engineering_book/ch08/ch08_1_1_data_quality.md)
  - [Data Coverage](ai_engineering_book/ch08/ch08_1_2_data_coverage.md)
  - [Data Quantity](ai_engineering_book/ch08/ch08_1_3_data_quantity.md)
  - [Data Acquisition and Annotation](ai_engineering_book/ch08/ch08_1_4_data_acquisition_and_annotation.md)
- [Data Augmentation and Synthesis](ai_engineering_book/ch08/ch08_2_data_augmentation_and_synthesis.md)
  - [Why Data Synthesis](ai_engineering_book/ch08/ch08_2_1_why_data_synthesis.md)
  - [Traditional Data Synthesis Techniques](ai_engineering_book/ch08/ch08_2_2_traditional_data_synthesis_techniques.md)
  - [AI-Powered Data Synthesis](ai_engineering_book/ch08/ch08_2_3_ai_powered_data_synthesis.md)
  - [Model Distillation](ai_engineering_book/ch08/ch08_2_4_model_distillation.md)
- [Data Processing](ai_engineering_book/ch08/ch08_3_data_processing.md)
  - [Inspect Data](ai_engineering_book/ch08/ch08_3_1_inspect_data.md)
  - [Deduplicate Data](ai_engineering_book/ch08/ch08_3_2_deduplicate_data.md)
  - [Clean and Filter Data](ai_engineering_book/ch08/ch08_3_3_clean_and_filter_data.md)
  - [Format Data](ai_engineering_book/ch08/ch08_3_4_format_data.md)
- [Summary](ai_engineering_book/ch08/ch08_4_summary.md)

## 9. Inference Optimization

- [Understanding Inference Optimization](ai_engineering_book/ch09/ch09_1_understanding_inference_optimization.md)
  - [Inference Overview](ai_engineering_book/ch09/ch09_1_1_inference_overview.md)
  - [Inference Performance Metrics](ai_engineering_book/ch09/ch09_1_2_inference_performance_metrics.md)
  - [AI Accelerators](ai_engineering_book/ch09/ch09_1_3_ai_accelerators.md)
- [Inference Optimization](ai_engineering_book/ch09/ch09_2_inference_optimization.md)
  - [Model Optimization](ai_engineering_book/ch09/ch09_2_1_model_optimization.md)
  - [Inference Service Optimization](ai_engineering_book/ch09/ch09_2_2_inference_service_optimization.md)
- [Summary](ai_engineering_book/ch09/ch09_3_summary.md)

## 10. AI Engineering Architecture and User Feedback

- [AI Engineering Architecture](ai_engineering_book/ch10/ch10_1_ai_engineering_architecture.md)
  - [Step 1. Enhance Context](ai_engineering_book/ch10/ch10_1_1_step_1_enhance_context.md)
  - [Step 2. Put in Guardrails](ai_engineering_book/ch10/ch10_1_2_step_2_put_in_guardrails.md)
  - [Step 3. Add Model Router and Gateway](ai_engineering_book/ch10/ch10_1_3_step_3_add_model_router_and_gateway.md)
  - [Step 4. Reduce Latency with Caches](ai_engineering_book/ch10/ch10_1_4_step_4_reduce_latency_with_caches.md)
  - [Step 5. Add Agent Patterns](ai_engineering_book/ch10/ch10_1_5_step_5_add_agent_patterns.md)
- [Monitoring and Observability](ai_engineering_book/ch10/ch10_2_monitoring_and_observability.md)
  - [Metrics](ai_engineering_book/ch10/ch10_2_1_metrics.md)
  - [Logs and Traces](ai_engineering_book/ch10/ch10_2_2_logs_and_traces.md)
  - [Drift Detection](ai_engineering_book/ch10/ch10_2_3_drift_detection.md)
- [AI Pipeline Orchestration](ai_engineering_book/ch10/ch10_3_ai_pipeline_orchestration.md)
- [User Feedback](ai_engineering_book/ch10/ch10_4_user_feedback.md)
  - [Extracting Conversational Feedback](ai_engineering_book/ch10/ch10_4_1_extracting_conversational_feedback.md)
  - [Feedback Design](ai_engineering_book/ch10/ch10_4_2_feedback_design.md)
  - [Feedback Limitations](ai_engineering_book/ch10/ch10_4_3_feedback_limitations.md)
- [Summary](ai_engineering_book/ch10/ch10_5_summary.md)

## Epilogue

## Index
