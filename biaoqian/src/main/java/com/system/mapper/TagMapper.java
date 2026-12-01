package com.system.mapper;

import com.system.entity.Tag;
import org.apache.ibatis.annotations.Param;
import java.util.List;

public interface TagMapper {
    List<Tag> findAll();
    
    Tag findById(@Param("id") Long id);
    
    List<Tag> findByInfoId(@Param("infoId") Long infoId);
    
    int insert(Tag tag);
    
    int update(Tag tag);
    
    int deleteById(@Param("id") Long id);
    
    int countInfoByTag(@Param("tagId") Long tagId);
    
    int countAll();
}

