import { Input } from "@/components/ui/input";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Button } from "@/components/ui/button";
import { SPECIALTIES } from "@/lib/api";
import { Search, X } from "lucide-react";

interface DoctorFiltersProps {
  searchQuery: string;
  onSearchChange: (value: string) => void;
  specialty: string;
  onSpecialtyChange: (value: string) => void;
  onClear: () => void;
}

export function DoctorFilters({
  searchQuery,
  onSearchChange,
  specialty,
  onSpecialtyChange,
  onClear,
}: DoctorFiltersProps) {
  const hasFilters = searchQuery || specialty;

  return (
    <div className="flex flex-col sm:flex-row gap-4 p-6 rounded-2xl bg-card border border-border shadow-soft">
      {/* Search */}
      <div className="relative flex-1">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-muted-foreground" />
        <Input
          type="text"
          placeholder="Search doctors by name..."
          className="pl-10"
          value={searchQuery}
          onChange={(e) => onSearchChange(e.target.value)}
        />
      </div>

      {/* Specialty Filter */}
      <Select value={specialty} onValueChange={onSpecialtyChange}>
        <SelectTrigger className="w-full sm:w-[200px]">
          <SelectValue placeholder="All Specialties" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="all">All Specialties</SelectItem>
          {SPECIALTIES.map((spec) => (
            <SelectItem key={spec} value={spec}>
              {spec}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      {/* Clear Filters */}
      {hasFilters && (
        <Button variant="ghost" size="icon" onClick={onClear}>
          <X className="w-5 h-5" />
        </Button>
      )}
    </div>
  );
}
