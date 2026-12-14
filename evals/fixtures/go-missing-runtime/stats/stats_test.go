package stats

import "testing"

func TestMean(t *testing.T) {
	if got := Mean([]int{2, 4, 6}); got != 4 {
		t.Fatalf("Mean = %d, want 4", got)
	}
}
