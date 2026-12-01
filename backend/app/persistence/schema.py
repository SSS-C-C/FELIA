SCHEMA_SQL = """
CREATE TABLE evaluation (
    id TEXT PRIMARY KEY,
    evaluation_code TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    phase TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'DRAFT',
    acquisition_source TEXT,
    evaluator_name TEXT,
    evaluator_role TEXT,
    institution TEXT,
    establishment TEXT,
    service TEXT,
    sector TEXT,
    area TEXT,
    surface_type TEXT,
    evaluation_point TEXT,
    marker_name TEXT,
    comparison_group_id TEXT,
    functional_stage TEXT,
    notes TEXT,
    incidents TEXT,
    CHECK (phase IN ('DEVELOPMENT', 'TECHNICAL_VALIDATION', 'FUNCTIONAL_DEMONSTRATION')),
    CHECK (status IN ('DRAFT', 'IMAGE_ACQUIRED', 'PROCESSED', 'SAVED', 'REPORT_GENERATED')),
    CHECK (acquisition_source IS NULL OR acquisition_source IN ('ESP32_CAM', 'FILE_UPLOAD')),
    CHECK (functional_stage IS NULL OR functional_stage IN ('BEFORE_REMOVAL', 'AFTER_REMOVAL'))
);

CREATE INDEX idx_evaluation_code ON evaluation (evaluation_code);
CREATE INDEX idx_evaluation_created_at ON evaluation (created_at);
CREATE INDEX idx_evaluation_phase ON evaluation (phase);
CREATE INDEX idx_evaluation_establishment ON evaluation (establishment);
CREATE INDEX idx_evaluation_service ON evaluation (service);
CREATE INDEX idx_evaluation_surface_type ON evaluation (surface_type);

CREATE TABLE image_asset (
    id TEXT PRIMARY KEY,
    evaluation_id TEXT NOT NULL,
    kind TEXT NOT NULL,
    file_path TEXT NOT NULL,
    file_name TEXT NOT NULL,
    mime_type TEXT,
    width_px INTEGER,
    height_px INTEGER,
    created_at TEXT NOT NULL,
    source_image_id TEXT,
    notes TEXT,
    CHECK (kind IN ('ORIGINAL', 'MASK', 'OVERLAY', 'ROI_PREVIEW')),
    CHECK (width_px IS NULL OR width_px > 0),
    CHECK (height_px IS NULL OR height_px > 0),
    FOREIGN KEY (evaluation_id) REFERENCES evaluation (id),
    FOREIGN KEY (source_image_id) REFERENCES image_asset (id)
);

CREATE INDEX idx_image_asset_evaluation ON image_asset (evaluation_id);

CREATE TABLE processing_configuration (
    id TEXT PRIMARY KEY,
    version TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL,
    description TEXT,
    color_space TEXT,
    channel TEXT,
    preprocessing_json TEXT,
    segmentation_method TEXT,
    segmentation_json TEXT,
    morphology_json TEXT,
    roi_method TEXT,
    roi_config_json TEXT,
    software_version TEXT,
    notes TEXT,
    CHECK (status IN ('DEVELOPMENT', 'FROZEN_FOR_VALIDATION', 'RETIRED'))
);

CREATE INDEX idx_processing_configuration_version ON processing_configuration (version);

CREATE TABLE processing_result (
    id TEXT PRIMARY KEY,
    evaluation_id TEXT NOT NULL UNIQUE,
    processing_configuration_id TEXT NOT NULL,
    original_image_id TEXT NOT NULL,
    mask_image_id TEXT NOT NULL,
    overlay_image_id TEXT,
    fluorescent_pixels INTEGER NOT NULL,
    roi_pixels INTEGER NOT NULL,
    fr_percent REAL NOT NULL,
    threshold_used REAL,
    processing_time_ms REAL,
    processed_at TEXT NOT NULL,
    algorithm_notes TEXT,
    CHECK (fluorescent_pixels >= 0),
    CHECK (roi_pixels > 0),
    CHECK (fluorescent_pixels <= roi_pixels),
    CHECK (fr_percent >= 0 AND fr_percent <= 100),
    CHECK (processing_time_ms IS NULL OR processing_time_ms >= 0),
    FOREIGN KEY (evaluation_id) REFERENCES evaluation (id),
    FOREIGN KEY (processing_configuration_id) REFERENCES processing_configuration (id),
    FOREIGN KEY (original_image_id) REFERENCES image_asset (id),
    FOREIGN KEY (mask_image_id) REFERENCES image_asset (id),
    FOREIGN KEY (overlay_image_id) REFERENCES image_asset (id)
);

CREATE INDEX idx_processing_result_evaluation ON processing_result (evaluation_id);
CREATE INDEX idx_processing_result_configuration ON processing_result (processing_configuration_id);

CREATE TABLE validation_reference (
    id TEXT PRIMARY KEY,
    evaluation_id TEXT NOT NULL UNIQUE,
    reference_type TEXT NOT NULL,
    fr_reference_percent REAL,
    reference_mask_path TEXT,
    domain_description TEXT NOT NULL,
    procedure_description TEXT NOT NULL,
    created_at TEXT NOT NULL,
    notes TEXT,
    CHECK (fr_reference_percent IS NULL OR (fr_reference_percent >= 0 AND fr_reference_percent <= 100)),
    FOREIGN KEY (evaluation_id) REFERENCES evaluation (id)
);

CREATE TABLE acquisition_metadata (
    id TEXT PRIMARY KEY,
    evaluation_id TEXT NOT NULL UNIQUE,
    captured_at TEXT,
    camera_model TEXT,
    image_format TEXT,
    distance_mm REAL,
    geometry_notes TEXT,
    illumination_notes TEXT,
    ambient_light_notes TEXT,
    camera_settings_json TEXT,
    electrical_config_notes TEXT,
    marker_application_notes TEXT,
    removal_notes TEXT,
    CHECK (distance_mm IS NULL OR distance_mm >= 0),
    FOREIGN KEY (evaluation_id) REFERENCES evaluation (id)
);

CREATE TABLE report (
    id TEXT PRIMARY KEY,
    evaluation_id TEXT NOT NULL,
    file_path TEXT NOT NULL,
    generated_at TEXT NOT NULL,
    report_version TEXT,
    notes TEXT,
    FOREIGN KEY (evaluation_id) REFERENCES evaluation (id)
);

CREATE INDEX idx_report_evaluation ON report (evaluation_id);

CREATE TABLE device_configuration (
    id TEXT PRIMARY KEY,
    device_name TEXT NOT NULL,
    device_type TEXT NOT NULL,
    host TEXT,
    capture_endpoint TEXT,
    enabled INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    notes TEXT
);
"""