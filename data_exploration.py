#!/usr/bin/env python3
"""
SDN Conflict Flow Data Exploration
Based on the paper "Detection and Classification of Conflict Flows in SDN Using ML Algorithms"
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter

# Set visualization style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

def load_and_explore_data(filepath):
    """Load and explore the dataset"""
    print("=" * 80)
    print("SDN Conflict Flow Dataset Exploration")
    print("=" * 80)
    
    # Load data
    print("Loading dataset...")
    df = pd.read_csv(filepath)
    print(f"\n✓ Successfully loaded {len(df)} records")
    
    # Basic information
    print("\n" + "=" * 80)
    print("1. Basic Information")
    print("=" * 80)
    print(f"Total records: {len(df)}")
    print(f"Number of features: {len(df.columns)}")
    print(f"Memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    
    print("\nFeature list:")
    for i, col in enumerate(df.columns, 1):
        dtype = str(df[col].dtype)
        nulls = df[col].isnull().sum()
        print(f"  {i:2d}. {col:20s} - {dtype:10s} (Missing values: {nulls})")
    
    # Target variable distribution
    print("\n" + "=" * 80)
    print("2. Target Variable Distribution (is_conflict)")
    print("=" * 80)
    conflict_dist = df['is_conflict'].value_counts()
    print(f"Normal traffic (0): {conflict_dist.get(0, 0):6d} ({conflict_dist.get(0, 0)/len(df)*100:5.2f}%)")
    print(f"Conflict traffic (1): {conflict_dist.get(1, 0):6d} ({conflict_dist.get(1, 0)/len(df)*100:5.2f}%)")
    
    # Conflict type distribution
    print("\n" + "=" * 80)
    print("3. Conflict Type Distribution (conflict_type)")
    print("=" * 80)
    conflict_types = df['conflict_type'].value_counts()
    for ctype, count in conflict_types.items():
        print(f"{str(ctype):25s}: {count:6d} ({count/len(df)*100:5.2f}%)")
    
    # Key feature statistics
    print("\n" + "=" * 80)
    print("4. Key Feature Statistics")
    print("=" * 80)
    
    # Priority distribution
    print("\nPriority distribution:")
    priority_dist = df['priority'].value_counts().sort_index()
    for priority, count in priority_dist.items():
        print(f"  Priority {priority:3d}: {count:6d} ({count/len(df)*100:5.2f}%)")
    
    # Action distribution
    print("\nAction distribution:")
    action_dist = df['action'].value_counts()
    for action, count in action_dist.items():
        print(f"  {action:10s}: {count:6d} ({count/len(df)*100:5.2f}%)")
    
    # Protocol distribution
    print("\nProtocol distribution:")
    protocol_dist = df['protocol'].value_counts()
    for protocol, count in protocol_dist.items():
        print(f"  Protocol {protocol:3d}: {count:6d} ({count/len(df)*100:5.2f}%)")
    
    # Numerical feature statistics
    print("\n" + "=" * 80)
    print("5. Numerical Feature Statistics")
    print("=" * 80)
    numeric_cols = ['byte_count', 'packet_count', 'hard_timeout', 'idle_timeout', 'duration_sec']
    print(df[numeric_cols].describe())
    
    # Relationship between features and target variable
    print("\n" + "=" * 80)
    print("6. Relationship between Features and Conflict")
    print("=" * 80)
    
    # Priority vs Conflict
    print("\nPriority vs Conflict:")
    priority_conflict = pd.crosstab(df['priority'], df['is_conflict'])
    print(priority_conflict)
    
    # Action vs Conflict
    print("\nAction vs Conflict:")
    action_conflict = pd.crosstab(df['action'], df['is_conflict'])
    print(action_conflict)
    
    return df

def visualize_data(df, output_dir='/home/claude'):
    """Visualize the data"""
    print("\n" + "=" * 80)
    print("7. Generate Visualizations")
    print("=" * 80)
    
    # Create plots
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    fig.suptitle('SDN Conflict Flow Dataset Analysis', fontsize=16, fontweight='bold')
    
    # 1. Conflict vs Normal traffic distribution
    conflict_counts = df['is_conflict'].value_counts()
    axes[0, 0].bar(['Normal', 'Conflict'], conflict_counts.values, color=['#2ecc71', '#e74c3c'])
    axes[0, 0].set_title('Flow Type Distribution')
    axes[0, 0].set_ylabel('Count')
    for i, v in enumerate(conflict_counts.values):
        axes[0, 0].text(i, v, f'{v}\n({v/len(df)*100:.1f}%)', ha='center', va='bottom')
    
    # 2. Priority distribution
    priority_counts = df['priority'].value_counts().sort_index()
    axes[0, 1].bar(priority_counts.index.astype(str), priority_counts.values, color='#3498db')
    axes[0, 1].set_title('Priority Distribution')
    axes[0, 1].set_xlabel('Priority')
    axes[0, 1].set_ylabel('Count')
    
    # 3. Action distribution
    action_counts = df['action'].value_counts()
    axes[0, 2].bar(action_counts.index, action_counts.values, color=['#9b59b6', '#f39c12'])
    axes[0, 2].set_title('Action Distribution')
    axes[0, 2].set_ylabel('Count')
    for i, (action, count) in enumerate(action_counts.items()):
        axes[0, 2].text(i, count, f'{count}\n({count/len(df)*100:.1f}%)', ha='center', va='bottom')
    
    # 4. Priority vs Conflict (Stacked Bar Chart)
    priority_conflict = pd.crosstab(df['priority'], df['is_conflict'])
    priority_conflict.plot(kind='bar', stacked=True, ax=axes[1, 0], color=['#2ecc71', '#e74c3c'])
    axes[1, 0].set_title('Priority vs Conflict')
    axes[1, 0].set_xlabel('Priority')
    axes[1, 0].set_ylabel('Count')
    axes[1, 0].legend(['Normal', 'Conflict'])
    axes[1, 0].tick_params(axis='x', rotation=0)
    
    # 5. Action vs Conflict (Grouped Bar Chart)
    action_conflict = pd.crosstab(df['action'], df['is_conflict'])
    action_conflict.plot(kind='bar', ax=axes[1, 1], color=['#2ecc71', '#e74c3c'])
    axes[1, 1].set_title('Action vs Conflict')
    axes[1, 1].set_xlabel('Action')
    axes[1, 1].set_ylabel('Count')
    axes[1, 1].legend(['Normal', 'Conflict'])
    axes[1, 1].tick_params(axis='x', rotation=45)
    
    # 6. Packet Count distribution
    axes[1, 2].hist([df[df['is_conflict']==0]['packet_count'], 
                     df[df['is_conflict']==1]['packet_count']], 
                    bins=20, label=['Normal', 'Conflict'], color=['#2ecc71', '#e74c3c'], alpha=0.7)
    axes[1, 2].set_title('Packet Count Distribution')
    axes[1, 2].set_xlabel('Packet Count')
    axes[1, 2].set_ylabel('Frequency')
    axes[1, 2].legend()
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/data_exploration.png', dpi=300, bbox_inches='tight')
    print(f"✓ Visualization saved: {output_dir}/data_exploration.png")
    
    return fig

if __name__ == "__main__":
    # Load data
    filepath = "/mnt/user-data/uploads/dataset_100k_batch.csv"
    df = load_and_explore_data(filepath)
    
    # Visualize
    fig = visualize_data(df)
    
    print("\n" + "=" * 80)
    print("Data exploration complete!")
    print("=" * 80)