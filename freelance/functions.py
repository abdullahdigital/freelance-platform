import uuid
import datetime
import random
import re
from typing import List, Dict, Any, Optional, Tuple

# --- Configuration & Mock Data (for demonstration) ---

MIN_JOB_TITLE_LENGTH = 10
MAX_JOB_TITLE_LENGTH = 100
MIN_JOB_DESCRIPTION_LENGTH = 50
MIN_PAYMENT_AMOUNT = 5.00
MAX_PAYMENT_AMOUNT = 5000.00
PLATFORM_FEE_PERCENTAGE = 0.10 # 10%

MOCK_USERS: Dict[str, Dict[str, Any]] = {}
MOCK_JOBS: Dict[str, Dict[str, Any]] = {}

# --- Utility Functions ---

def generate_unique_id() -> str:
    """Generates a unique identifier for users, jobs, or transactions."""
    return str(uuid.uuid4())

def get_current_timestamp() -> str:
    """Returns the current UTC time as an ISO string."""
    return datetime.datetime.utcnow().isoformat()

def is_valid_email(email: str) -> bool:
    """Validates an email address format."""
    # Basic regex for email validation
    regex = r'^\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b$'
    return re.match(regex, email) is not None

# --- Section 1: User Profile Management (approx. 70 lines) ---

class UserProfileManager:
    """Manages creation, retrieval, and updates of user profiles."""

    def __init__(self, user_db: Dict[str, Dict[str, Any]]):
        self._db = user_db

    def create_user_profile(self, username: str, email: str, user_type: str) -> Optional[Dict[str, Any]]:
        """
        Creates a new basic user profile.

        Args:
            username: Unique username.
            email: User's email address.
            user_type: 'client' or 'freelancer'.

        Returns:
            The newly created profile dictionary or None on failure.
        """
        if not is_valid_email(email) or user_type not in ['client', 'freelancer']:
            print("Error: Invalid email or user type.")
            return None

        user_id = generate_unique_id()
        new_profile = {
            "user_id": user_id,
            "username": username,
            "email": email,
            "user_type": user_type,
            "is_active": True,
            "created_at": get_current_timestamp(),
            "profile_details": {},
            "skills": []
        }
        self._db[user_id] = new_profile
        return new_profile

    def get_user_profile(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves a user profile by ID."""
        return self._db.get(user_id)

    def update_profile_details(self, user_id: str, new_details: Dict[str, Any]) -> bool:
        """Updates nested profile details (e.g., bio, location)."""
        profile = self.get_user_profile(user_id)
        if profile:
            profile["profile_details"].update(new_details)
            return True
        return False

    def add_user_skill(self, user_id: str, skill: str) -> bool:
        """Adds a new skill to a freelancer's profile."""
        profile = self.get_user_profile(user_id)
        if profile and profile['user_type'] == 'freelancer' and skill not in profile['skills']:
            profile['skills'].append(skill)
            return True
        return False

    def deactivate_user(self, user_id: str) -> bool:
        """Sets the user's active status to False."""
        profile = self.get_user_profile(user_id)
        if profile:
            profile['is_active'] = False
            return True
        return False

# --- Section 2: Job Posting Validation (approx. 60 lines) ---

def validate_job_post(job_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Validates a job posting data dictionary based on defined constraints.

    Returns:
        A tuple (is_valid, error_messages).
    """
    errors: List[str] = []

    # 1. Check required fields
    required_fields = ['client_id', 'title', 'description', 'budget', 'duration_days']
    for field in required_fields:
        if field not in job_data or not job_data[field]:
            errors.append(f"Missing required field: {field}")

    if errors:
        return False, errors

    # 2. Validate title length
    title_len = len(job_data['title'])
    if not (MIN_JOB_TITLE_LENGTH <= title_len <= MAX_JOB_TITLE_LENGTH):
        errors.append(f"Title must be between {MIN_JOB_TITLE_LENGTH} and {MAX_JOB_TITLE_LENGTH} characters.")

    # 3. Validate description length
    desc_len = len(job_data['description'])
    if desc_len < MIN_JOB_DESCRIPTION_LENGTH:
        errors.append(f"Description must be at least {MIN_JOB_DESCRIPTION_LENGTH} characters long.")

    # 4. Validate budget amount
    try:
        budget = float(job_data['budget'])
        if not (MIN_PAYMENT_AMOUNT <= budget <= MAX_PAYMENT_AMOUNT):
            errors.append(f"Budget must be between ${MIN_PAYMENT_AMOUNT:.2f} and ${MAX_PAYMENT_AMOUNT:.2f}.")
    except (TypeError, ValueError):
        errors.append("Budget must be a valid numeric amount.")

    # 5. Validate client_id existence (MOCK implementation)
    # In a real app, this would query the DB
    if job_data['client_id'] not in MOCK_USERS:
         errors.append(f"Client ID '{job_data['client_id']}' does not exist.")


    return not bool(errors), errors

def create_job_post(job_data: Dict[str, Any], job_db: Dict[str, Dict[str, Any]]) -> Optional[str]:
    """Creates a job post if validation passes."""
    is_valid, errors = validate_job_post(job_data)
    if is_valid:
        job_id = generate_unique_id()
        job_post = {
            "job_id": job_id,
            "status": "open", # open, assigned, completed, cancelled
            "posted_at": get_current_timestamp(),
            **job_data
        }
        job_db[job_id] = job_post
        return job_id
    else:
        print(f"Job posting failed validation: {errors}")
        return None

# --- Section 3: Payment Simulation (approx. 80 lines) ---

class PaymentSimulator:
    """Simulates payment and fee calculation processes."""

    def __init__(self, platform_fee: float):
        self.platform_fee = platform_fee

    def calculate_fees(self, amount: float) -> Dict[str, float]:
        """Calculates platform fee and net payout."""
        if amount <= 0:
            return {"gross_amount": 0.0, "platform_fee": 0.0, "net_payout": 0.0}

        platform_fee = round(amount * self.platform_fee, 2)
        net_payout = round(amount - platform_fee, 2)

        return {
            "gross_amount": round(amount, 2),
            "platform_fee": platform_fee,
            "net_payout": net_payout
        }

    def simulate_escrow_deposit(self, client_id: str, job_id: str, amount: float) -> Optional[Dict[str, Any]]:
        """Simulates a client depositing funds into escrow."""
        if amount < MIN_PAYMENT_AMOUNT:
            print("Error: Deposit amount is too low.")
            return None

        transaction_id = generate_unique_id()
        transaction = {
            "transaction_id": transaction_id,
            "type": "escrow_deposit",
            "from_user": client_id,
            "to_job": job_id,
            "amount": amount,
            "status": "pending_release",
            "timestamp": get_current_timestamp()
        }
        # In a real system, this would interact with a payment gateway/database
        print(f"Simulated DEPOSIT of ${amount:.2f} for Job {job_id} by Client {client_id}.")
        return transaction

    def simulate_freelancer_payout(self, job_id: str, freelancer_id: str, gross_amount: float) -> Optional[Dict[str, Any]]:
        """Simulates releasing funds from escrow and applying fees."""
        fees = self.calculate_fees(gross_amount)

        transaction_id = generate_unique_id()
        transaction = {
            "transaction_id": transaction_id,
            "type": "payout",
            "from_job": job_id,
            "to_user": freelancer_id,
            "gross_amount": fees["gross_amount"],
            "platform_fee": fees["platform_fee"],
            "net_payout": fees["net_payout"],
            "status": "paid",
            "timestamp": get_current_timestamp()
        }
        # In a real system, this would trigger an actual bank transfer
        print(f"Simulated PAYOUT: Net ${fees['net_payout']:.2f} to Freelancer {freelancer_id} for Job {job_id}.")
        print(f"   (Gross: ${fees['gross_amount']:.2f}, Fee: ${fees['platform_fee']:.2f})")
        return transaction

# --- Section 4: Review Analysis (approx. 70 lines) ---

def calculate_average_rating(reviews: List[Dict[str, Any]]) -> float:
    """Calculates the average star rating from a list of review objects."""
    if not reviews:
        return 0.0

    total_rating = sum(r.get('rating', 0) for r in reviews)
    return round(total_rating / len(reviews), 2)

def analyze_review_sentiment(review_text: str) -> str:
    """
    Simulates a basic sentiment analysis (Positive, Neutral, Negative).

    In a real system, this would use an NLP library (like NLTK or SpaCy).
    """
    positive_keywords = ["great", "excellent", "fast", "professional", "perfect", "highly recommend", "satisfied"]
    negative_keywords = ["poor", "slow", "bad", "unprofessional", "disappointed", "never again", "issue"]

    text_lower = review_text.lower()
    positive_count = sum(1 for kw in positive_keywords if kw in text_lower)
    negative_count = sum(1 for kw in negative_keywords if kw in text_lower)

    if positive_count > negative_count and positive_count >= 1:
        return "Positive"
    elif negative_count > positive_count:
        return "Negative"
    else:
        return "Neutral"

def process_new_review(review_data: Dict[str, Any]) -> Dict[str, Any]:
    """Processes a new review, including basic validation and sentiment analysis."""
    required_fields = ['job_id', 'reviewer_id', 'reviewed_id', 'rating', 'comment']
    for field in required_fields:
        if field not in review_data:
            raise ValueError(f"Missing required field in review data: {field}")

    if not (1 <= review_data['rating'] <= 5):
        raise ValueError("Rating must be between 1 and 5.")

    sentiment = analyze_review_sentiment(review_data['comment'])

    review_id = generate_unique_id()
    processed_review = {
        "review_id": review_id,
        "sentiment": sentiment,
        "timestamp": get_current_timestamp(),
        **review_data
    }
    return processed_review

def generate_review_summary(all_reviews: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Generates a statistical summary from a list of reviews."""
    total_count = len(all_reviews)
    avg_rating = calculate_average_rating(all_reviews)

    sentiment_counts = {'Positive': 0, 'Neutral': 0, 'Negative': 0}
    for review in all_reviews:
        sentiment = review.get('sentiment', 'Neutral')
        sentiment_counts[sentiment] = sentiment_counts.get(sentiment, 0) + 1

    return {
        "total_reviews": total_count,
        "average_rating": avg_rating,
        "sentiment_breakdown": sentiment_counts
    }

# --- Section 5: Admin Tools (approx. 60 lines) ---

class AdminTools:
    """Functions for moderator/administrator oversight and maintenance."""

    def __init__(self, user_manager: UserProfileManager, job_db: Dict[str, Dict[str, Any]]):
        self._user_manager = user_manager
        self._job_db = job_db

    def find_users_by_email_regex(self, pattern: str) -> List[Dict[str, Any]]:
        """Finds users whose email matches a given regex pattern."""
        matching_users: List[Dict[str, Any]] = []
        try:
            compiled_pattern = re.compile(pattern)
        except re.error as e:
            print(f"Invalid regex pattern: {e}")
            return []

        for user_id, profile in self._user_manager._db.items():
            if compiled_pattern.match(profile['email']):
                matching_users.append(profile)

        return matching_users

    def manually_update_job_status(self, job_id: str, new_status: str) -> bool:
        """Allows an admin to override a job's status."""
        valid_statuses = ['open', 'assigned', 'completed', 'cancelled', 'suspended']
        if new_status not in valid_statuses:
            print(f"Error: Invalid status '{new_status}'.")
            return False

        if job_id in self._job_db:
            old_status = self._job_db[job_id]['status']
            self._job_db[job_id]['status'] = new_status
            print(f"Admin: Job {job_id} status updated from '{old_status}' to '{new_status}'.")
            return True
        print(f"Error: Job ID {job_id} not found.")
        return False

    def get_platform_revenue_summary(self, transactions: List[Dict[str, Any]]) -> Dict[str, float]:
        """Calculates total platform fees collected from payout transactions."""
        total_revenue = 0.0
        payout_count = 0
        for tx in transactions:
            if tx.get('type') == 'payout':
                total_revenue += tx.get('platform_fee', 0.0)
                payout_count += 1

        return {
            "total_revenue": round(total_revenue, 2),
            "number_of_payouts": payout_count
        }

    def purge_inactive_users(self, days_inactive: int) -> int:
        """Simulates purging/archiving users marked as inactive for X days."""
        # In this mock, we only count the inactive users since we don't have a 'last_activity' field
        # and we don't want to modify MOCK_USERS in a simplified example.
        purged_count = 0
        current_time = datetime.datetime.utcnow()
        for user_id, profile in self._user_manager._db.items():
            if not profile.get('is_active', True):
                # Imagine a check like: (current_time - last_activity_date).days > days_inactive
                purged_count += 1
                # print(f"Archiving user: {user_id}")
        
        print(f"Simulated purge/archive of {purged_count} inactive users.")
        return purged_count

# --- Section 6: Proposal and Bid Management ---

class ProposalManager:
    """Manages the lifecycle of freelancer proposals submitted to jobs."""

    def __init__(self, job_db: Dict[str, Dict[str, Any]]):
        self._job_db = job_db
        self.MOCK_PROPOSALS: Dict[str, Dict[str, Any]] = {}

    def validate_proposal(self, job_id: str, proposal_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validates a freelancer's proposal against job and platform constraints.
        """
        errors: List[str] = []
        job = self._job_db.get(job_id)

        if not job or job['status'] != 'open':
            errors.append("Job is not found or not open for proposals.")
            return False, errors

        # 1. Check required fields
        required_fields = ['freelancer_id', 'proposed_budget', 'proposed_duration_days', 'cover_letter']
        for field in required_fields:
            if field not in proposal_data or not proposal_data[field]:
                errors.append(f"Missing required field: {field}")
        
        if errors:
            return False, errors

        # 2. Validate budget constraints
        try:
            budget = float(proposal_data['proposed_budget'])
            if budget <= 0.0 or budget > job.get('budget', MAX_PAYMENT_AMOUNT * 2):
                errors.append("Proposed budget is invalid or exceeds platform limits.")
        except (TypeError, ValueError):
            errors.append("Proposed budget must be a valid number.")

        # 3. Validate duration
        try:
            duration = int(proposal_data['proposed_duration_days'])
            if duration <= 0 or duration > 365:
                errors.append("Proposed duration must be a positive integer within a year.")
        except (TypeError, ValueError):
            errors.append("Proposed duration must be a valid integer.")

        # 4. Check if freelancer has already bid (simple check)
        # This would require a more complex search in a real database
        for prop in self.MOCK_PROPOSALS.values():
            if prop['job_id'] == job_id and prop['freelancer_id'] == proposal_data['freelancer_id']:
                errors.append("Freelancer has already submitted a proposal for this job.")
                break

        return not bool(errors), errors

    def submit_proposal(self, job_id: str, proposal_data: Dict[str, Any]) -> Optional[str]:
        """Submits a new, validated proposal."""
        is_valid, errors = self.validate_proposal(job_id, proposal_data)
        if not is_valid:
            print(f"Proposal submission failed: {errors}")
            return None

        proposal_id = generate_unique_id()
        new_proposal = {
            "proposal_id": proposal_id,
            "job_id": job_id,
            "status": "pending", # accepted, rejected, pending
            "submitted_at": get_current_timestamp(),
            **proposal_data
        }
        self.MOCK_PROPOSALS[proposal_id] = new_proposal
        print(f"Proposal {proposal_id} submitted successfully for Job {job_id}.")
        return proposal_id

    def accept_proposal(self, proposal_id: str, admin_override: bool = False) -> bool:
        """
        Marks a proposal as accepted and updates the job status.
        In a real app, this would also trigger escrow/contract generation.
        """
        proposal = self.MOCK_PROPOSALS.get(proposal_id)
        if not proposal:
            print("Error: Proposal not found.")
            return False

        job = self._job_db.get(proposal['job_id'])
        if not job:
            print("Error: Linked job not found.")
            return False

        if job['status'] != 'open' and not admin_override:
            print("Error: Job status is not 'open'. Cannot accept proposals.")
            return False

        proposal['status'] = 'accepted'
        job['status'] = 'assigned'
        job['assigned_freelancer_id'] = proposal['freelancer_id']
        job['accepted_proposal_id'] = proposal_id

        print(f"Proposal {proposal_id} accepted. Job {job['job_id']} assigned to {proposal['freelancer_id']}.")
        return True

# --- Section 7: Milestone and Contract Management ---

def create_milestone_plan(job_id: str, milestones: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Creates a set of project milestones for an assigned job.

    Each milestone dict should contain 'description' and 'amount'.
    """
    total_milestone_amount = sum(m.get('amount', 0) for m in milestones)
    
    # Simple check: Ensure total milestone amount is reasonable
    if total_milestone_amount < MIN_PAYMENT_AMOUNT:
        raise ValueError("Total milestone amount is too low.")

    milestone_list = []
    for i, m in enumerate(milestones):
        milestone_id = generate_unique_id()
        milestone_list.append({
            "milestone_id": milestone_id,
            "job_id": job_id,
            "description": m.get('description', f"Milestone {i+1}"),
            "amount": round(m.get('amount', 0.0), 2),
            "status": "pending_escrow", # pending_escrow, funded, completed, paid
            "due_date": m.get('due_date', None),
            "created_at": get_current_timestamp()
        })

    print(f"Milestone plan created for Job {job_id} with {len(milestone_list)} steps.")
    return milestone_list

def update_milestone_status(milestone_list: List[Dict[str, Any]], milestone_id: str, new_status: str) -> bool:
    """Updates the status of a specific project milestone."""
    valid_statuses = ['funded', 'completed', 'paid', 'disputed']
    if new_status not in valid_statuses:
        print(f"Invalid status: {new_status}")
        return False

    for milestone in milestone_list:
        if milestone['milestone_id'] == milestone_id:
            old_status = milestone['status']
            milestone['status'] = new_status
            print(f"Milestone {milestone_id} status updated: {old_status} -> {new_status}.")
            
            # Additional logic for triggering payments/notifications would go here
            if new_status == 'completed':
                 print("Notification: Client should review and release funds for this milestone.")
                 
            return True

    print(f"Milestone ID {milestone_id} not found.")
    return False

def generate_digital_contract_summary(job_data: Dict[str, Any], proposal_data: Dict[str, Any]) -> str:
    """
    Generates a basic text summary of the digital contract. 
    (Placeholder for a full contract generation PDF/HTML function).
    """
    contract_summary = f"""
--- DIGITAL SERVICE AGREEMENT ---
Date: {get_current_timestamp()}
Job ID: {job_data['job_id']}
Client: {job_data['client_id']}
Freelancer: {proposal_data['freelancer_id']}

PROJECT: {job_data['title']}
DESCRIPTION: {job_data['description'][:100]}...

AGREED TERMS:
    Total Compensation: ${proposal_data['proposed_budget']:.2f}
    Estimated Duration: {proposal_data['proposed_duration_days']} days
    Platform Fee: {PLATFORM_FEE_PERCENTAGE * 100}% (Applied to Freelancer Payout)

This agreement is governed by the platform's terms of service.
"""
    return contract_summary

# --- Section 8: Withdrawal Management ---

class WithdrawalManager:
    """Handles freelancer requests to withdraw accumulated earnings."""

    def __init__(self, platform_fee: float):
        self._platform_fee = platform_fee
        self.MOCK_BALANCE: Dict[str, float] = {} # Mock user balance
        self.MOCK_WITHDRAWALS: Dict[str, Dict[str, Any]] = {}
        self.MIN_WITHDRAWAL_AMOUNT = 20.00
    
    def get_user_available_balance(self, user_id: str) -> float:
        """Retrieves the mock available balance for a user."""
        # In a real app, this would query the transaction ledger.
        return self.MOCK_BALANCE.get(user_id, 0.0)

    def request_withdrawal(self, user_id: str, amount: float) -> Optional[str]:
        """
        Processes a freelancer's request to withdraw funds.
        """
        available_balance = self.get_user_available_balance(user_id)
        errors: List[str] = []

        if amount < self.MIN_WITHDRAWAL_AMOUNT:
            errors.append(f"Withdrawal amount must be at least ${self.MIN_WITHDRAWAL_AMOUNT:.2f}.")
        
        if amount > available_balance:
            errors.append(f"Insufficient funds. Available: ${available_balance:.2f}.")

        # Placeholder for checking payment account details existence
        # if not has_valid_payout_details(user_id): 
        #     errors.append("Payout account details are missing or invalid.")
        
        if errors:
            print(f"Withdrawal failed: {errors}")
            return None

        # Simulation: Deduct from mock balance immediately upon request
        self.MOCK_BALANCE[user_id] = round(available_balance - amount, 2)

        withdrawal_id = generate_unique_id()
        withdrawal_record = {
            "withdrawal_id": withdrawal_id,
            "user_id": user_id,
            "amount": round(amount, 2),
            "status": "pending_processing", # processing, complete, failed
            "requested_at": get_current_timestamp()
        }
        self.MOCK_WITHDRAWALS[withdrawal_id] = withdrawal_record
        print(f"Withdrawal request {withdrawal_id} submitted for ${amount:.2f}.")
        return withdrawal_id
    
    def process_withdrawal_batch(self, withdrawal_list: List[str]) -> Dict[str, str]:
        """
        Simulates an administrative batch process to finalize withdrawals.
        """
        results = {}
        for w_id in withdrawal_list:
            withdrawal = self.MOCK_WITHDRAWALS.get(w_id)
            if withdrawal and withdrawal['status'] == 'pending_processing':
                # In a real app, this is where the bank/gateway interaction happens
                withdrawal['status'] = 'complete'
                results[w_id] = "Success"
            else:
                results[w_id] = "Failed or already processed"
        
        print(f"Batch withdrawal processing complete. Results: {results}")
        return results


# --- Section 9: Job Matching and Recommendation ---

def get_job_required_skills(job_data: Dict[str, Any]) -> List[str]:
    """Extracts a list of required skills from a job posting description and tags."""
    # A simplified implementation: In a real app, this uses NLP or structured tagging.
    description = job_data.get('description', '').lower()
    tags = job_data.get('tags', [])

    # Basic keyword extraction simulation
    required_skills = set(tags)
    if 'react' in description or 'frontend' in description:
        required_skills.add('React')
    if 'python' in description or 'backend' in description:
        required_skills.add('Python')
    if 'design' in description or 'figma' in description:
        required_skills.add('UI/UX Design')
    
    return list(required_skills)

def calculate_skill_match_score(freelancer_skills: List[str], required_skills: List[str]) -> float:
    """Calculates a match score based on shared skills."""
    if not required_skills:
        return 0.0 # Cannot match if no skills are required

    freelancer_skill_set = set(s.lower() for s in freelancer_skills)
    required_skill_set = set(r.lower() for r in required_skills)

    # Intersection: Skills the freelancer has that the job needs
    matched_skills = freelancer_skill_set.intersection(required_skill_set)
    
    # Match score: Percentage of required skills that are matched
    score = (len(matched_skills) / len(required_skill_set)) * 100.0
    
    # Weighting: Add a small bonus if the freelancer has 'advanced' skills (e.g., more than 5)
    if len(freelancer_skill_set) > 5:
        score += 5.0 

    return min(round(score, 2), 100.0) # Cap score at 100

def recommend_jobs_to_freelancer(
    freelancer_id: str, 
    user_manager: UserProfileManager, 
    job_db: Dict[str, Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Generates a list of recommended open jobs for a given freelancer, sorted by match score.
    """
    freelancer_profile = user_manager.get_user_profile(freelancer_id)
    if not freelancer_profile or freelancer_profile['user_type'] != 'freelancer':
        return []

    freelancer_skills = freelancer_profile.get('skills', [])
    recommendations: List[Dict[str, Any]] = []

    for job_id, job_data in job_db.items():
        if job_data['status'] == 'open':
            required_skills = get_job_required_skills(job_data)
            match_score = calculate_skill_match_score(freelancer_skills, required_skills)
            
            # Only recommend jobs with a minimum match score (e.g., 50%)
            if match_score >= 50.0:
                recommendations.append({
                    "job_id": job_id,
                    "title": job_data['title'],
                    "budget": job_data['budget'],
                    "match_score": match_score,
                    "required_skills": required_skills
                })

    # Sort the recommendations in descending order of match score
    recommendations.sort(key=lambda x: x['match_score'], reverse=True)
    
    print(f"Generated {len(recommendations)} job recommendations for freelancer {freelancer_id}.")
    return recommendations

def find_best_freelancers_for_job(
    job_id: str, 
    job_db: Dict[str, Dict[str, Any]], 
    user_db: Dict[str, Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Generates a list of matching freelancers for a job, sorted by score.
    (This is essentially the reverse of the above function).
    """
    job_data = job_db.get(job_id)
    if not job_data:
        return []
    
    required_skills = get_job_required_skills(job_data)
    if not required_skills:
        return []

    candidate_freelancers: List[Dict[str, Any]] = []

    for user_id, profile in user_db.items():
        if profile['user_type'] == 'freelancer' and profile['is_active']:
            freelancer_skills = profile.get('skills', [])
            match_score = calculate_skill_match_score(freelancer_skills, required_skills)
            
            if match_score >= 60.0: # Higher minimum for client view
                # In a real app, also factor in rating, completed jobs, etc.
                candidate_freelancers.append({
                    "freelancer_id": user_id,
                    "username": profile['username'],
                    "match_score": match_score,
                    # Placeholder for mock average rating retrieval
                    "average_rating": random.uniform(3.5, 5.0) 
                })

    candidate_freelancers.sort(key=lambda x: (x['match_score'], x['average_rating']), reverse=True)
    return candidate_freelancers[:10] # Top 10 matches only


# --- Example Integration ---
# Note: You would need to ensure the MOCK_USERS and MOCK_JOBS variables are accessible
# from the previous code blocks for this to run correctly.
# user_manager.add_user_skill(user_id_2, 'React')
# recommendations = recommend_jobs_to_freelancer(user_id_2, user_manager, MOCK_JOBS)

# --- Section 10: In-Platform Messaging/Chat ---

class ChatManager:
    """Manages the creation and logging of job-specific chat messages."""
    
    def __init__(self):
        # Key: chat_thread_id, Value: List of message dictionaries
        self.MOCK_CHATS: Dict[str, List[Dict[str, Any]]] = {}
        self.MOCK_THREAD_LINKS: Dict[str, str] = {} # Key: job_id, Value: chat_thread_id

    def initialize_job_chat_thread(self, job_id: str, user1_id: str, user2_id: str) -> Optional[str]:
        """
        Initializes a new chat thread associated with an awarded job.
        Should only be called after a job is assigned.
        """
        if job_id in self.MOCK_THREAD_LINKS:
            print(f"Error: Chat thread already exists for Job {job_id}.")
            return self.MOCK_THREAD_LINKS[job_id]

        chat_thread_id = generate_unique_id()
        self.MOCK_CHATS[chat_thread_id] = []
        self.MOCK_THREAD_LINKS[job_id] = chat_thread_id
        
        # Log the initiation message
        self.log_message(
            chat_thread_id, 
            "System", 
            f"Chat initiated for Job {job_id} between {user1_id} and {user2_id}.",
            is_system=True
        )
        return chat_thread_id

    def log_message(self, thread_id: str, sender_id: str, content: str, is_system: bool = False) -> Optional[Dict[str, Any]]:
        """
        Logs a new message to the specified chat thread.
        """
        if thread_id not in self.MOCK_CHATS:
            print(f"Error: Chat thread ID {thread_id} not found.")
            return None

        if not content.strip():
            print("Error: Message content cannot be empty.")
            return None
            
        message_id = generate_unique_id()
        message = {
            "message_id": message_id,
            "sender_id": sender_id,
            "content": content,
            "timestamp": get_current_timestamp(),
            "is_read": False,
            "is_system": is_system
        }
        self.MOCK_CHATS[thread_id].append(message)
        return message

    def get_thread_messages(self, thread_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Retrieves the latest messages from a thread."""
        thread = self.MOCK_CHATS.get(thread_id, [])
        # Return the last 'limit' messages
        return thread[-limit:]

    def mark_messages_as_read(self, thread_id: str, receiver_id: str) -> int:
        """
        Marks all unread messages intended for the receiver as read.
        """
        thread = self.MOCK_CHATS.get(thread_id, [])
        read_count = 0
        
        for message in thread:
            # Mark unread messages not sent by the receiver as read
            if not message['is_read'] and message['sender_id'] != receiver_id:
                message['is_read'] = True
                read_count += 1
                
        print(f"Thread {thread_id}: Marked {read_count} messages as read for {receiver_id}.")
        return read_count

    def search_thread_history(self, thread_id: str, keyword: str) -> List[Dict[str, Any]]:
        """
        Performs a simple keyword search within a chat thread's message content.
        """
        thread = self.MOCK_CHATS.get(thread_id, [])
        keyword_lower = keyword.lower()
        
        results = [
            msg for msg in thread 
            if keyword_lower in msg['content'].lower()
        ]
        return results