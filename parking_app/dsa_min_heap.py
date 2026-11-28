"""
ParkEase DSA Binary Min-Heap Emergency Priority Dispatch Engine
Time Complexity:
- Push incoming request: O(log n)
- Peak inspection (peek root): O(1)
- Pop most urgent vehicle: O(log n)

Priority Levels:
- P1: Ambulance & Critical Medical Emergency (Urgency Key: 1)
- P2: Urgent Transit / Flight Departure / Doctor on Call (Urgency Key: 2)
- P3: Pre-booked Standard Reservation (Urgency Key: 3)
- P4: Walk-in / General Queue (Urgency Key: 4)
"""

import heapq
import time
from datetime import datetime
from django.utils import timezone


PRIORITY_TIER_CONFIG = {
    'P1': {
        'key': 1,
        'title': 'P1: Ambulance & Critical Medical Emergency',
        'badge': 'AMBULANCE / CRITICAL PATIENT',
        'color': 'rose',
        'description': 'Life-critical transport, ambulances, and active hospital emergency transfers.',
    },
    'P2': {
        'key': 2,
        'title': 'P2: Urgent Transit / Airport Express / Doctor on Call',
        'badge': 'URGENT TRANSIT / FLIGHT RUSH',
        'color': 'amber',
        'description': 'Time-sensitive airport flight departure or hospital emergency medical consultant.',
    },
    'P3': {
        'key': 3,
        'title': 'P3: Pre-booked Standard Reservation',
        'badge': 'PRE-BOOKED STANDARD',
        'color': 'emerald',
        'description': 'Standard guaranteed pre-booked digital parking reservation.',
    },
    'P4': {
        'key': 4,
        'title': 'P4: Walk-in / General Queue',
        'badge': 'GENERAL WALK-IN',
        'color': 'slate',
        'description': 'On-spot general parking queue arrival.',
    },
}


class EmergencyRequest:
    """
    Heap Node representing an incoming parking dispatch request.
    Keyed primarily on urgency (lower key = higher urgency)
    and secondarily on timestamp (FIFO tie-breaking).
    """
    def __init__(self, priority_tier, vehicle_plate, guest_name="", vehicle_type="emergency_car", facility_id=None, reference_code=None, emergency_type=None, facility_name="", driver_name=None):
        self.priority_tier = priority_tier if priority_tier in PRIORITY_TIER_CONFIG else 'P3'
        self.urgency_key = PRIORITY_TIER_CONFIG[self.priority_tier]['key']
        self.timestamp = time.time()
        self.created_at_iso = timezone.now().isoformat()
        self.vehicle_plate = vehicle_plate
        self.guest_name = driver_name or guest_name
        self.emergency_type = emergency_type or vehicle_type
        self.vehicle_type = self.emergency_type
        self.facility_id = facility_id
        self.facility_name = facility_name
        self.reference_code = reference_code

    def __lt__(self, other):
        if self.urgency_key != other.urgency_key:
            return self.urgency_key < other.urgency_key
        return self.timestamp < other.timestamp

    def to_dict(self):
        return {
            'priority_tier': self.priority_tier,
            'urgency_key': self.urgency_key,
            'title': PRIORITY_TIER_CONFIG[self.priority_tier]['title'],
            'badge': PRIORITY_TIER_CONFIG[self.priority_tier]['badge'],
            'vehicle_plate': self.vehicle_plate,
            'guest_name': self.guest_name,
            'vehicle_type': self.vehicle_type,
            'reference_code': self.reference_code,
            'created_at_iso': self.created_at_iso,
        }


class BinaryMinHeapPriorityQueue:
    """
    Classic Binary Min-Heap Priority Queue using a complete binary tree structure.
    Parent index: (i - 1) // 2
    Left child: 2 * i + 1
    Right child: 2 * i + 2
    """
    def __init__(self):
        self.heap = []
        self.operations_log = []

    def push(self, request):
        """
        Pushes a new request into the min-heap.
        Time Complexity: O(log n) via bubble-up (sift-up).
        """
        heapq.heappush(self.heap, request)
        self.operations_log.append({
            'action': 'PUSH',
            'time_complexity': 'O(log n)',
            'tier': request.priority_tier,
            'plate': request.vehicle_plate,
            'heap_size_after': len(self.heap),
        })

    def peek(self):
        """
        Inspects the highest urgency element at the root of the min-heap.
        Time Complexity: O(1) peak inspection.
        """
        if not self.heap:
            return None
        return self.heap[0]

    def pop(self):
        """
        Extracts the highest urgency request (root node) and re-balances the heap.
        Time Complexity: O(log n) via sift-down.
        """
        if not self.heap:
            return None
        popped = heapq.heappop(self.heap)
        self.operations_log.append({
            'action': 'POP_MIN',
            'time_complexity': 'O(log n)',
            'dispatched_tier': popped.priority_tier,
            'plate': popped.vehicle_plate,
            'heap_size_after': len(self.heap),
        })
        return popped

    def size(self):
        return len(self.heap)

    def is_empty(self):
        return len(self.heap) == 0

    def __len__(self):
        return len(self.heap)

    def get_heap_state(self):
        """Returns array-based heap representation with tree index mappings."""
        nodes = []
        for idx, item in enumerate(self.heap):
            parent_idx = (idx - 1) // 2 if idx > 0 else None
            left_idx = 2 * idx + 1 if (2 * idx + 1) < len(self.heap) else None
            right_idx = 2 * idx + 2 if (2 * idx + 2) < len(self.heap) else None
            nodes.append({
                'index': idx,
                'parent_index': parent_idx,
                'left_child': left_idx,
                'right_child': right_idx,
                'data': item.to_dict(),
            })
        return nodes


def execute_emergency_priority_dispatch(facility, slot, vehicle_plate, priority_tier='P3', emergency_type='emergency_car', guest_name='', reference_code=None):
    """
    Executes the Binary Min-Heap Priority Dispatch cycle for an incoming booking.
    1. Initializes Binary Min-Heap.
    2. Simulates existing priority transit queue items if any.
    3. Pushes incoming vehicle in O(log n).
    4. Peeks highest urgency vehicle in O(1).
    5. Pops most urgent vehicle in O(log n).
    6. Confirms emergency bay allocation.
    Returns: telemetry dictionary for booking storage and UI transparency.
    """
    queue = BinaryMinHeapPriorityQueue()

    # If facility has other active priority requests, seed queue for realistic DSA simulation
    if facility.is_emergency_priority_hub:
        if priority_tier in ['P1', 'P2']:
            queue.push(EmergencyRequest('P3', 'DL-04-AB-1002', 'General Pre-booked', 'sedan', facility.id))
            queue.push(EmergencyRequest('P4', 'UP-14-XY-9001', 'Walk-in Driver', 'compact', facility.id))

    # Push incoming vehicle into Binary Min-Heap: O(log n)
    incoming_request = EmergencyRequest(
        priority_tier=priority_tier,
        vehicle_plate=vehicle_plate,
        guest_name=guest_name,
        vehicle_type=emergency_type,
        facility_id=facility.id,
        reference_code=reference_code
    )
    queue.push(incoming_request)

    # Peak inspection: O(1)
    peak_root = queue.peek()

    # Pop most urgent vehicle: O(log n)
    dispatched = queue.pop()

    telemetry = {
        'algorithm': 'Binary Min-Heap Priority Queue',
        'time_complexity_push': 'O(log n)',
        'time_complexity_peek': 'O(1)',
        'time_complexity_pop': 'O(log n)',
        'incoming_tier': priority_tier,
        'urgency_key': incoming_request.urgency_key,
        'tier_title': PRIORITY_TIER_CONFIG.get(priority_tier, {}).get('title', 'Standard'),
        'badge': PRIORITY_TIER_CONFIG.get(priority_tier, {}).get('badge', 'STANDARD'),
        'dispatched_slot_number': slot.slot_number if slot else 'N/A',
        'is_emergency_bay': slot.is_emergency_reserved if slot else False,
        'heap_operations': queue.operations_log,
        'heap_state': queue.get_heap_state(),
        'facility_hub_type': 'Hospital & Medical Centre' if facility.is_hospital else ('Airport & Flight Transit' if facility.is_airport else 'General Commercial'),
        'dispatched_at': timezone.now().isoformat(),
    }

    return telemetry
