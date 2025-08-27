"""
Mock data generators for BSC AI Applications testing.

Provides realistic mock data for various application types including
medical data, imaging metadata, and research study data.
"""

import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import uuid


class MockDataGenerator:
    """Generate realistic mock data for testing."""
    
    # Common data sets
    FIRST_NAMES = ['Alice', 'Bob', 'Charlie', 'Diana', 'Eve', 'Frank', 'Grace', 'Henry']
    LAST_NAMES = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis']
    
    MEDICAL_CONDITIONS = [
        'Alzheimer\'s Disease',
        'Frontotemporal Dementia',
        'Primary Progressive Aphasia',
        'Mild Cognitive Impairment',
        'Vascular Dementia',
        'Parkinson\'s Disease',
        'Multiple Sclerosis',
        'Stroke'
    ]
    
    IMAGING_MODALITIES = ['T1w', 'T2w', 'FLAIR', 'DWI', 'fMRI', 'rsfMRI', 'DTI', 'SWI']
    
    SCANNERS = [
        'Siemens Prisma 3T',
        'Siemens Skyra 3T', 
        'GE Discovery MR750 3T',
        'Philips Ingenia 3T',
        'Siemens Verio 3T'
    ]
    
    @classmethod
    def generate_participant(cls, participant_id: str = None) -> Dict[str, Any]:
        """Generate a mock research participant."""
        if participant_id is None:
            participant_id = f"sub-{random.randint(1000, 9999):04d}"
        
        age = random.randint(18, 89)
        return {
            'participant_id': participant_id,
            'first_name': random.choice(cls.FIRST_NAMES),
            'last_name': random.choice(cls.LAST_NAMES),
            'age': age,
            'date_of_birth': (datetime.now() - timedelta(days=age*365 + random.randint(0, 365))).strftime('%Y-%m-%d'),
            'gender': random.choice(['M', 'F', 'Other']),
            'handedness': random.choice(['Right', 'Left', 'Ambidextrous']),
            'education_years': random.randint(8, 20),
            'email': f"{participant_id.lower()}@example.com",
            'phone': f"555-{random.randint(100, 999):03d}-{random.randint(1000, 9999):04d}",
            'enrollment_date': (datetime.now() - timedelta(days=random.randint(0, 730))).strftime('%Y-%m-%d')
        }
    
    @classmethod
    def generate_medical_record(cls, participant_id: str = None) -> Dict[str, Any]:
        """Generate mock medical record data."""
        if participant_id is None:
            participant_id = f"P{random.randint(1000, 9999):04d}"
        
        return {
            'participant_id': participant_id,
            'medical_record_number': f"MRN{random.randint(100000, 999999):06d}",
            'primary_diagnosis': random.choice(cls.MEDICAL_CONDITIONS),
            'secondary_diagnoses': random.sample(cls.MEDICAL_CONDITIONS, k=random.randint(0, 3)),
            'symptom_onset_date': (datetime.now() - timedelta(days=random.randint(30, 1095))).strftime('%Y-%m-%d'),
            'disease_duration_months': random.randint(6, 60),
            'medications': [f"medication_{i}" for i in range(random.randint(1, 5))],
            'allergies': random.choice([[], ['Penicillin'], ['Sulfa'], ['Latex', 'Shellfish']]),
            'family_history': random.choice([True, False]),
            'smoking_status': random.choice(['Never', 'Former', 'Current']),
            'alcohol_use': random.choice(['None', 'Occasional', 'Regular', 'Heavy'])
        }
    
    @classmethod
    def generate_imaging_session(cls, participant_id: str = None, session_id: str = None) -> Dict[str, Any]:
        """Generate mock imaging session metadata."""
        if participant_id is None:
            participant_id = f"sub-{random.randint(1000, 9999):04d}"
        if session_id is None:
            session_id = f"ses-{random.randint(100, 999):03d}"
        
        return {
            'participant_id': participant_id,
            'session_id': session_id,
            'scan_date': (datetime.now() - timedelta(days=random.randint(0, 365))).strftime('%Y-%m-%d'),
            'scanner': random.choice(cls.SCANNERS),
            'field_strength': '3T',
            'sequences': random.sample(cls.IMAGING_MODALITIES, k=random.randint(3, 6)),
            'scan_duration_minutes': random.randint(45, 120),
            'technician': f"tech_{random.randint(1, 10):02d}",
            'quality_rating': random.choice(['Excellent', 'Good', 'Fair', 'Poor']),
            'motion_rating': random.choice(['Minimal', 'Mild', 'Moderate', 'Severe']),
            'incidental_findings': random.choice([None, 'Small vessel disease', 'Microbleeds', 'Atrophy'])
        }
    
    @classmethod
    def generate_mriqc_metrics(cls, sequence_type: str = 'T1w') -> Dict[str, float]:
        """Generate realistic MRIQC quality metrics."""
        base_metrics = {
            'T1w': {
                'snr': (15.0, 25.0),
                'cnr': (2.5, 4.5), 
                'fber': (1000.0, 2000.0),
                'efc': (0.4, 0.6),
                'fwhm_avg': (2.5, 3.5),
                'qi_1': (0.0, 0.2),
                'qi_2': (0.0, 0.2),
                'cjv': (0.3, 0.5)
            },
            'BOLD': {
                'snr': (20.0, 40.0),
                'tsnr': (30.0, 60.0),
                'dvars': (15.0, 25.0),
                'fd_mean': (0.1, 0.3),
                'fd_perc': (5.0, 15.0),
                'gsr_x': (0.0, 0.2),
                'gsr_y': (0.0, 0.2)
            }
        }
        
        metrics_ranges = base_metrics.get(sequence_type, base_metrics['T1w'])
        return {
            metric: random.uniform(min_val, max_val)
            for metric, (min_val, max_val) in metrics_ranges.items()
        }
    
    @classmethod
    def generate_neuropsych_scores(cls) -> Dict[str, float]:
        """Generate mock neuropsychological test scores."""
        return {
            'mmse_total': random.randint(15, 30),
            'moca_total': random.randint(12, 30),
            'cdr_sum_of_boxes': round(random.uniform(0.0, 18.0), 1),
            'faq_total': random.randint(0, 30),
            'npi_total': random.randint(0, 144),
            'geriatric_depression_scale': random.randint(0, 15),
            'digit_span_forward': random.randint(4, 9),
            'digit_span_backward': random.randint(2, 8),
            'trails_a_time': random.randint(20, 180),
            'trails_b_time': random.randint(45, 300),
            'verbal_fluency_animals': random.randint(8, 25),
            'verbal_fluency_letters': random.randint(6, 20),
            'boston_naming_test': random.randint(12, 15)
        }
    
    @classmethod
    def generate_study_data(cls, study_id: str, n_participants: int = 50) -> pd.DataFrame:
        """Generate a complete study dataset."""
        participants = []
        
        for i in range(n_participants):
            participant_id = f"{study_id}_sub-{i+1:03d}"
            
            # Basic demographics
            participant = cls.generate_participant(participant_id)
            
            # Medical data
            medical_data = cls.generate_medical_record(participant_id)
            
            # Imaging session
            imaging_data = cls.generate_imaging_session(participant_id)
            
            # Quality metrics
            t1w_metrics = cls.generate_mriqc_metrics('T1w')
            bold_metrics = cls.generate_mriqc_metrics('BOLD')
            
            # Neuropsych scores
            neuropsych_data = cls.generate_neuropsych_scores()
            
            # Combine all data
            combined_data = {
                **participant,
                **medical_data,
                **imaging_data,
                **{f't1w_{k}': v for k, v in t1w_metrics.items()},
                **{f'bold_{k}': v for k, v in bold_metrics.items()},
                **neuropsych_data
            }
            
            participants.append(combined_data)
        
        return pd.DataFrame(participants)
    
    @classmethod
    def generate_clinical_note(cls, note_type: str = 'assessment') -> str:
        """Generate mock clinical notes."""
        templates = {
            'assessment': [
                f"Patient presents with {random.choice(cls.MEDICAL_CONDITIONS)}. ",
                f"Symptoms began approximately {random.randint(6, 36)} months ago. ",
                f"Patient reports {random.choice(['memory difficulties', 'behavioral changes', 'language problems', 'movement difficulties'])}. ",
                f"Family history is {random.choice(['positive', 'negative'])} for neurological conditions. ",
                f"Cognitive testing reveals {random.choice(['mild', 'moderate', 'severe'])} impairment. ",
                f"Recommending {random.choice(['follow-up in 6 months', 'neuropsychological testing', 'brain imaging', 'speech therapy'])}."
            ],
            'progress': [
                f"Patient returns for follow-up visit. ",
                f"Since last visit, symptoms have {random.choice(['remained stable', 'progressed', 'improved slightly'])}. ",
                f"Current medications include {random.choice(['donepezil', 'memantine', 'rivastigmine'])}. ",
                f"Side effects: {random.choice(['none reported', 'mild nausea', 'dizziness', 'appetite changes'])}. ",
                f"Plan: {random.choice(['continue current medications', 'adjust dosage', 'add new medication'])}."
            ]
        }
        
        return ''.join(templates.get(note_type, templates['assessment']))
    
    @classmethod
    def generate_consent_text(cls) -> str:
        """Generate mock consent form text."""
        return """
        You are being asked to participate in a research study investigating brain changes
        in aging and dementia. This study involves brain imaging using magnetic resonance
        imaging (MRI) and cognitive testing. The procedures in this study are considered
        research and are not part of your regular medical care.
        
        The total time commitment is approximately 3-4 hours over 2 visits. During the
        first visit, you will complete cognitive tests and questionnaires. During the
        second visit, you will have an MRI scan of your brain.
        
        Risks of participating include minimal discomfort during the MRI scan and
        potential anxiety from test performance. There are no known long-term risks.
        
        Benefits may include early detection of cognitive changes and contribution to
        scientific knowledge that may help others in the future.
        
        Your participation is voluntary and you may withdraw at any time without penalty.
        All information will be kept confidential according to institutional policies.
        """
    
    @classmethod
    def generate_api_test_data(cls) -> Dict[str, Any]:
        """Generate data for API endpoint testing."""
        return {
            'valid_request': {
                'sample_id': random.randint(1, 100),
                'value': round(random.uniform(0.0, 10.0), 2),
                'metadata': {
                    'timestamp': datetime.now().isoformat(),
                    'version': '1.0.0',
                    'source': 'test_data_generator'
                }
            },
            'invalid_requests': [
                {'sample_id': -1},  # Invalid ID
                {'value': 'not_a_number'},  # Invalid type
                {},  # Missing required fields
                {'sample_id': None, 'value': None}  # Null values
            ]
        }
    
    @classmethod
    def generate_performance_test_data(cls, size: str = 'small') -> Dict[str, Any]:
        """Generate data for performance testing."""
        sizes = {
            'small': 100,
            'medium': 1000, 
            'large': 10000,
            'xl': 50000
        }
        
        n_records = sizes.get(size, sizes['small'])
        
        return {
            'participants': [cls.generate_participant() for _ in range(n_records)],
            'imaging_sessions': [cls.generate_imaging_session() for _ in range(n_records//2)],
            'medical_records': [cls.generate_medical_record() for _ in range(n_records)]
        }


@dataclass
class MockFileData:
    """Mock file data for testing file operations."""
    filename: str
    content: str
    content_type: str
    size_bytes: int
    
    @classmethod
    def csv_file(cls, data: pd.DataFrame = None):
        """Create mock CSV file."""
        if data is None:
            data = pd.DataFrame({
                'id': range(1, 6),
                'value': [0.5, 1.0, 1.5, 2.0, 2.5],
                'category': ['A', 'B', 'A', 'C', 'B']
            })
        
        content = data.to_csv(index=False)
        return cls(
            filename='test_data.csv',
            content=content,
            content_type='text/csv',
            size_bytes=len(content.encode())
        )
    
    @classmethod
    def json_file(cls, data: Dict[str, Any] = None):
        """Create mock JSON file."""
        if data is None:
            data = MockDataGenerator.generate_api_test_data()
        
        import json
        content = json.dumps(data, indent=2)
        return cls(
            filename='test_data.json',
            content=content,
            content_type='application/json',
            size_bytes=len(content.encode())
        )
    
    @classmethod
    def text_file(cls, content: str = None):
        """Create mock text file."""
        if content is None:
            content = MockDataGenerator.generate_clinical_note()
        
        return cls(
            filename='test_note.txt',
            content=content,
            content_type='text/plain',
            size_bytes=len(content.encode())
        )